#!/usr/bin/env python3
"""Batch KYB verification of US business entities with the SignalGrid Data Actor on Apify.

Actor: https://apify.com/signalgrid-data/us-business-entity-kyb-verifier
Sources: NY DOS, TX Comptroller/SOS, CO SOS, CT SOS, OR SOS, San Francisco registered
businesses, Chicago business licenses, GLEIF LEI, SEC EDGAR.

Note: this Actor checks public business registries. It does not screen OFAC or other
sanctions lists.

Usage:
  export APIFY_TOKEN="your-apify-api-token"
  python3 verify_kyb.py                              # runs the built-in sample batch
  python3 verify_kyb.py "Stripe|NY" "Shopify|TX"      # "Company Name|STATE" (state optional)
  python3 verify_kyb.py --csv vendors.csv            # CSV with columns companyName,state
  python3 verify_kyb.py --search "Acme LLC"          # discovery search instead of verify
  python3 verify_kyb.py --json                       # print raw JSON instead of a table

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

ACTOR = "signalgrid-data~us-business-entity-kyb-verifier"
ENDPOINT = (
    f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
    "?timeout=300&format=json"
)
SUPPORTED_STATES = {"NY", "TX", "CO", "CT", "OR", "SF", "CHI"}
SAMPLE_BATCH = [
    {"companyName": "Stripe", "state": "NY"},
    {"companyName": "Apple Inc"},
    {"companyName": "Shopify", "state": "TX"},
]


def parse_target(text: str) -> dict:
    name, _, state = text.partition("|")
    item: dict = {"companyName": name.strip()}
    if not item["companyName"]:
        raise SystemExit(f"Empty company name in {text!r}")
    state = state.strip().upper()
    if state:
        if state not in SUPPORTED_STATES:
            print(
                f"Note: {state} is not one of the state/metro registries {sorted(SUPPORTED_STATES)}; "
                "the Actor will still cross-check GLEIF and SEC EDGAR.",
                file=sys.stderr,
            )
        item["state"] = state
    return item


def read_csv(path: str) -> list[dict]:
    rows: list[dict] = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            name = (row.get("companyName") or "").strip()
            if not name:
                continue
            item = {"companyName": name}
            state = (row.get("state") or "").strip().upper()
            if state:
                item["state"] = state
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


def print_table(items: list[dict]) -> None:
    header = (
        f"{'KYB STATUS':<18} {'CONF':<5} {'QUERY':<26} {'LEGAL NAME':<32} "
        f"{'SRC':<6} {'STATUS':<10} {'LEI':<21} TICKER"
    )
    print(header)
    print("-" * len(header))
    review = 0
    for it in items:
        kyb = it.get("kybStatus")
        if kyb is None:
            kyb = "(search result)"
        elif kyb != "VERIFIED_ACTIVE":
            review += 1
        conf = it.get("confidenceScore")
        print(
            f"{str(kyb):<18} "
            f"{'' if conf is None else str(conf):<5} "
            f"{str(it.get('query') or ''):<26.26} "
            f"{str(it.get('legalName') or ''):<32.32} "
            f"{str(it.get('source') or ''):<6} "
            f"{str(it.get('status') or ''):<10.10} "
            f"{str(it.get('lei') or ''):<21} "
            f"{it.get('secTicker') or ''}"
        )
    if review:
        print(
            f"\n{review} row(s) are not VERIFIED_ACTIVE (VERIFIED_INACTIVE, FEDERAL_ONLY, or UNVERIFIED). "
            "Route them to manual review."
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify US business entities (KYB) via SignalGrid Data on Apify.")
    ap.add_argument("targets", nargs="*", help='"Company Name|STATE" entries, e.g. "Stripe|NY"')
    ap.add_argument("--csv", help="CSV file with columns companyName,state")
    ap.add_argument("--search", help="Run search mode for this business name instead of verify mode")
    ap.add_argument("--max-results", type=int, default=10, help="Search mode: max results per source")
    ap.add_argument("--json", action="store_true", help="Print raw JSON output")
    ap.add_argument("--out", help="Write raw JSON results to this file")
    args = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set APIFY_TOKEN in your environment (Apify Console > Settings > API & Integrations).")

    if args.search:
        payload = {
            "mode": "search",
            "query": args.search,
            "states": sorted(SUPPORTED_STATES),
            "includeGleif": True,
            "includeSec": True,
            "activeOnly": False,
            "maxResultsPerSource": args.max_results,
        }
    else:
        verifications: list[dict] = []
        if args.csv:
            verifications.extend(read_csv(args.csv))
        verifications.extend(parse_target(t) for t in args.targets)
        if not verifications:
            verifications = SAMPLE_BATCH
            print("No input given; running the sample batch.", file=sys.stderr)
        payload = {
            "mode": "verify",
            "verifications": verifications,
            "includeGleif": True,
            "includeSec": True,
            "activeOnly": False,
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
