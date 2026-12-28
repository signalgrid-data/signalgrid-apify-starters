#!/usr/bin/env python3
"""SignalGrid Data — US Business Entity KYB Verifier quickstart. Python 3.9+, standard library only."""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items"


def build_input(args):
    target = {"companyName": args.company or "SHOPIFY (USA) INC.", "state": args.state}
    if args.file_number:
        target["fileNumber"] = args.file_number
    elif args.company is None and args.state == "TX":
        target["fileNumber"] = "32067163983"
    return {
        "mode": "verify",
        "verifications": [target],
        "includeGleif": True,
        "includeSec": True,
    }


def main():
    parser = argparse.ArgumentParser(description="US Business Entity KYB Verifier by SignalGrid Data")
    parser.add_argument("--company", default=None)
    parser.add_argument("--state", default="TX", type=str.upper, choices=["NY", "TX", "CO", "CT", "OR", "SF", "CHI"])
    parser.add_argument("--file-number", default=None)
    parser.add_argument("--input", help="Path to a JSON file containing a complete Actor input")
    parser.add_argument("--dry-run", action="store_true", help="Print the request without running the Actor")
    args = parser.parse_args()

    if args.input:
        with open(args.input, encoding="utf-8") as f:
            payload = json.load(f)
    else:
        payload = build_input(args)

    if args.dry_run:
        print(json.dumps({"endpoint": ENDPOINT, "input": payload}, indent=2))
        return 0

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        print("Set the APIFY_TOKEN environment variable.", file=sys.stderr)
        return 1

    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=310) as response:
            items = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        print(f"Apify returned HTTP {error.code}: {detail}", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Request failed: {error.reason}", file=sys.stderr)
        return 1

    if not isinstance(items, list):
        print("Expected a JSON array from Apify.", file=sys.stderr)
        return 1

    print(json.dumps(items, indent=2, ensure_ascii=False))
    review = sum(1 for item in items if item.get("kybStatus") != "VERIFIED_ACTIVE")
    print(f"{len(items)} record(s) returned; {review} need review.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
