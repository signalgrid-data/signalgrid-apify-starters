#!/usr/bin/env python3
"""Batch-verify US contractor licenses with the SignalGrid Data Actor on Apify.

Actor: https://apify.com/signalgrid-data/us-contractor-license-verifier
States: CA (CSLB), TX (TDLR), FL (DBPR), WA (L&I), OR (CCB), NYC (DOB)

Usage:
  export APIFY_TOKEN="your-apify-api-token"
  python3 verify_contractors.py                       # runs the built-in sample batch
  python3 verify_contractors.py CA:1100000 OR:100215   # STATE:LICENSE pairs
  python3 verify_contractors.py --csv roster.csv      # CSV with columns state,licenseNumber,businessName
  python3 verify_contractors.py --json                # print raw JSON instead of a table

Standard library only (no pip install). The token is read from the APIFY_TOKEN
environment variable and is never written to disk.

For general organization and estimation purposes only; not tax, legal, or accounting advice.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request

ACTOR = "signalgrid-data~us-contractor-license-verifier"
ENDPOINT = (
    f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
    "?timeout=300&format=json"
)
SUPPORTED_STATES = {"CA", "TX", "FL", "WA", "OR", "NYC"}
SAMPLE_BATCH = [
    {"state": "CA", "licenseNumber": "1100000"},
    {"state": "OR", "licenseNumber": "100215"},
    {"state": "FL", "licenseNumber": "CBC006231"},
    {"state": "WA", "licenseNumber": "ECOSTSC758NN"},
]


def parse_pair(pair: str) -> dict:
    if ":" not in pair:
        raise SystemExit(f"Expected STATE:LICENSE, got {pair!r}")
    state, license_number = pair.split(":", 1)
    state = state.strip().upper()
    if state not in SUPPORTED_STATES:
        raise SystemExit(f"Unsupported state {state!r}. Use one of {sorted(SUPPORTED_STATES)}.")
    return {"state": state, "licenseNumber": license_number.strip()}


def read_csv(path: str) -> list[dict]:
    rows: list[dict] = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            state = (row.get("state") or "").strip().upper()
            if not state:
                continue
            if state not in SUPPORTED_STATES:
                print(f"Skipping unsupported state {state!r}", file=sys.stderr)
                continue
            item = {"state": state}
            if (row.get("licenseNumber") or "").strip():
                item["licenseNumber"] = row["licenseNumber"].strip()
            if (row.get("businessName") or "").strip():
                item["businessName"] = row["businessName"].strip()
            if len(item) == 1:
                print(f"Skipping {state} row with no licenseNumber or businessName", file=sys.stderr)
                continue
            rows.append(item)
    return rows


def run_actor(token: str, payload: dict, retries: int = 3) -> list[dict]:
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            ENDPOINT,
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=320) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", "replace")[:500]
            # 408 = sync run exceeded 300 s; 429 = rate limited; 5xx = transient.
            if err.code in (408, 429, 500, 502, 503, 504) and attempt < retries:
                wait = 5 * attempt
                print(f"HTTP {err.code}; retrying in {wait}s ({attempt}/{retries})", file=sys.stderr)
                time.sleep(wait)
                continue
            raise SystemExit(f"Apify request failed: HTTP {err.code} {detail}")
        except urllib.error.URLError as err:
            if attempt < retries:
                time.sleep(5 * attempt)
                continue
            raise SystemExit(f"Network error calling Apify: {err.reason}")
    return []


def verdict(item: dict) -> str:
    flags = item.get("complianceFlags") or []
    if "SOURCE_UNAVAILABLE" in flags or item.get("status") == "SOURCE_UNAVAILABLE":
        return "MANUAL_CHECK"
    return "PASS" if item.get("compliancePass") else "FAIL"


def print_table(items: list[dict]) -> None:
    header = f"{'RESULT':<13} {'ST':<4} {'LICENSE':<16} {'BUSINESS':<32} {'STATUS':<18} {'EXPIRES':<11} FLAGS"
    print(header)
    print("-" * len(header))
    for it in items:
        print(
            f"{verdict(it):<13} "
            f"{(it.get('state') or ''):<4} "
            f"{str(it.get('licenseNumber') or ''):<16.16} "
            f"{str(it.get('businessName') or ''):<32.32} "
            f"{str(it.get('status') or ''):<18.18} "
            f"{str(it.get('expirationDate') or ''):<11} "
            f"{','.join(it.get('complianceFlags') or [])}"
        )
    manual = sum(1 for it in items if verdict(it) == "MANUAL_CHECK")
    if manual:
        print(
            f"\n{manual} row(s) marked MANUAL_CHECK: the state source was unreachable "
            "(for example Florida DBPR blocking datacenter IPs). Check those on the state site; "
            "they are not failed licenses."
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify US contractor licenses via SignalGrid Data on Apify.")
    ap.add_argument("pairs", nargs="*", help="STATE:LICENSE pairs, e.g. CA:1100000")
    ap.add_argument("--csv", help="CSV file with columns state,licenseNumber,businessName")
    ap.add_argument("--expiring-within-days", type=int, default=30)
    ap.add_argument("--json", action="store_true", help="Print raw JSON output")
    ap.add_argument("--out", help="Write raw JSON results to this file")
    args = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set APIFY_TOKEN in your environment (Apify Console > Settings > API & Integrations).")

    verifications: list[dict] = []
    if args.csv:
        verifications.extend(read_csv(args.csv))
    verifications.extend(parse_pair(p) for p in args.pairs)
    if not verifications:
        verifications = SAMPLE_BATCH
        print("No input given; running the sample batch.", file=sys.stderr)

    payload = {
        "mode": "verify",
        "expiringWithinDays": args.expiring_within_days,
        "verifications": verifications,
    }
    items = run_actor(token, payload)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(items, fh, indent=2)
    if args.json:
        print(json.dumps(items, indent=2))
    else:
        print_table(items)


if __name__ == "__main__":
    main()
