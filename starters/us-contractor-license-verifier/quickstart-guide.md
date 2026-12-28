# US Contractor License Scraper & Verifier (CSLB, TX, FL, WA)

Starter examples by **SignalGrid Data** for the [Contractor License Verifier](https://apify.com/signalgrid-data/us-contractor-license-verifier) Actor on Apify.

Verify US contractor licenses across California (CSLB), Texas (TDLR), Washington (L&I), Oregon (CCB), Florida (DBPR), and New York City (DOB). Each verification returns a compliance pass/fail result, compliance flags, expiration details, and bond or insurance information where the registry publishes it.

## Requirements

- An Apify account and API token from **Apify Console → Settings → API & Integrations**
- Node.js 18 or later, or Python 3.9 or later
- No third-party packages

## Quick start

Set your token in your shell environment without saving it to this repository:

```bash
export APIFY_TOKEN='YOUR_APIFY_TOKEN'
```

Preview the request without running the Actor:

```bash
node quickstart.mjs --dry-run
python3 quickstart.py --dry-run
```

Run a live verification:

```bash
node quickstart.mjs --state CA --license 1100000
python3 quickstart.py --state CA --license 1100000
```

Results are printed to standard output as JSON. A short review summary is printed to standard error.

## Batch verification

Save a complete Actor input as `input.json` and run:

```bash
node quickstart.mjs --input input.json
python3 quickstart.py --input input.json
```

Example `input.json`:

```json
{
  "mode": "verify",
  "expiringWithinDays": 30,
  "verifications": [
    {
      "state": "CA",
      "licenseNumber": "1100000"
    },
    {
      "state": "WA",
      "licenseNumber": "ECOSTSC758NN"
    }
  ]
}
```

The synchronous endpoint is intended for small requests and waits up to 300 seconds. For larger batches, start an asynchronous run at `POST https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/runs`.

## Example output

Abbreviated or recorded output from a December 2026 run:

```json
{
  "recordType": "compliance_verification",
  "found": true,
  "compliancePass": true,
  "complianceFlags": [],
  "query": {
    "state": "CA",
    "licenseNumber": "1100000",
    "businessName": null
  },
  "state": "CA",
  "licenseNumber": "1100000",
  "businessName": "UNDERWOOD CONSTRUCTION",
  "status": "ACTIVE",
  "isActive": true,
  "issueDate": "2022-12-22",
  "expirationDate": "2028-12-31",
  "daysUntilExpiration": 736,
  "tradeClassification": "B - GENERAL BUILDING",
  "bondAmount": 25000,
  "bondCompany": "MERCHANTS BONDING COMPANY (MUTUAL)",
  "insuranceStatus": "EXEMPT (No Employees Certified)",
  "city": "LAGUNA BEACH",
  "county": null,
  "postalCode": "92652",
  "sourceAgency": "California Contractors State License Board (CSLB)",
  "sourceUrl": "https://www.cslb.ca.gov/OnlineServices/CheckLicenseII/LicenseDetail.aspx?LicNum=1100000",
  "verifiedAt": "2026-12-26T03:14:57.659Z"
}
```

## Reviewing results

Approve automatically only when found is true and compliancePass is true. If complianceFlags contains SOURCE_UNAVAILABLE, send the row to a manual check; it does not mean the license is missing. Review EXPIRING_SOON warnings even when compliancePass is true.

## No-code integrations

- **Clay:** follow `clay-http-enrichment.json`.
- **Make.com:** follow `make-http-module.md`.

## AI agents with MCP

**Cursor:** copy the top-level `mcpServers` object from `mcp-config.json` into `~/.cursor/mcp.json`. Replace `YOUR_APIFY_TOKEN` locally, or remove `headers` to use OAuth.

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=signalgrid-data/us-contractor-license-verifier",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

**Claude Desktop:** add a custom connector with this URL and sign in to Apify:

`https://mcp.apify.com/?tools=signalgrid-data/us-contractor-license-verifier`

Alternatively, use the `claudeDesktop` object from `mcp-config.json` as the contents of `claude_desktop_config.json`. It uses the `mcp-remote` bridge, which requires Node.js, and signs in through your browser.

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.apify.com/?tools=signalgrid-data/us-contractor-license-verifier"
      ]
    }
  }
}
```

Example prompt: *Verify California CSLB contractor license 1100000 and Washington contractor license ECOSTSC758NN. Show license status, expiration, bond details, and any compliance flags.*

## Pricing

$0.005 per verification plus $0.005 per run at Standard prices (up to 1 GB of memory). See the [Actor's pricing tab](https://apify.com/signalgrid-data/us-contractor-license-verifier) for current prices.

## Publishing this starter kit

Rename `github-starter-README.md` to `README.md` when copying this folder to the SignalGrid Data GitHub organization.

## License

MIT License

Copyright (c) 2026 SignalGrid Data

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

The license covers these starter files. The hosted Actor is a separate service.

## Disclaimer

SignalGrid Data is independent and is not affiliated with the data sources or with OpenCorporates. Results are based on public records and do not replace an official verification.
