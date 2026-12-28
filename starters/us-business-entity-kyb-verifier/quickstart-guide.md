# US Business Entity Search & KYB Verifier (9 State & LEI APIs)

Starter examples by **SignalGrid Data** for the [US Business Entity KYB Verifier](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) Actor on Apify.

Enrich B2B company records with US business registration data from New York, Texas, Colorado, Connecticut, Oregon, San Francisco, and Chicago, cross-checked against GLEIF LEI and SEC EDGAR. Use it as a US-focused OpenCorporates alternative for vendor onboarding and CRM enrichment.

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
node quickstart.mjs --company "SHOPIFY (USA) INC." --state TX --file-number 32067163983
python3 quickstart.py --company "SHOPIFY (USA) INC." --state TX --file-number 32067163983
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
  "verifications": [
    {
      "companyName": "SHOPIFY (USA) INC.",
      "state": "TX",
      "fileNumber": "32067163983"
    }
  ],
  "includeGleif": true,
  "includeSec": true
}
```

The synchronous endpoint is intended for small requests and waits up to 300 seconds. For larger batches, start an asynchronous run at `POST https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/runs`.

## Example output

Abbreviated or recorded output from a December 2026 run:

```json
{
  "recordType": "kyb-verification",
  "source": "TX",
  "jurisdiction": "TX",
  "entityId": "32067163983",
  "legalName": "SHOPIFY (USA) INC.",
  "entityType": "Foreign Corporation / LLC",
  "status": "ACTIVE",
  "rawStatus": "RTTB:A",
  "formationDate": "2017-09-01",
  "city": "NEW YORK",
  "state": "NY",
  "postalCode": "10011",
  "lei": null,
  "secCik": "0001594805",
  "secTicker": "SHOP",
  "sourceUrl": "https://mycpa.cpa.state.tx.us/coa/",
  "query": "Shopify",
  "matchScore": 1,
  "kybStatus": "VERIFIED_ACTIVE",
  "confidenceScore": 90,
  "deltaStatus": null,
  "deltaChanges": null,
  "sourcesChecked": [
    "TX",
    "GLEIF",
    "SEC"
  ],
  "scrapedAt": "2026-12-26T03:43:25.262Z"
}
```

## Reviewing results

Send rows to manual review when kybStatus is not VERIFIED_ACTIVE. Compare legalName with the input company and with gleifMatch.legalName and secMatch.legalName. GLEIF and SEC matches are retrieved separately and can refer to a different or related entity. For a more precise lookup, add fileNumber, lei, or ticker to the verification object.

## No-code integrations

- **Clay:** follow `clay-http-enrichment.json`.
- **Make.com:** follow `make-http-module.md`.

## AI agents with MCP

**Cursor:** copy the top-level `mcpServers` object from `mcp-config.json` into `~/.cursor/mcp.json`. Replace `YOUR_APIFY_TOKEN` locally, or remove `headers` to use OAuth.

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=signalgrid-data/us-business-entity-kyb-verifier",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

**Claude Desktop:** add a custom connector with this URL and sign in to Apify:

`https://mcp.apify.com/?tools=signalgrid-data/us-business-entity-kyb-verifier`

Alternatively, use the `claudeDesktop` object from `mcp-config.json` as the contents of `claude_desktop_config.json`. It uses the `mcp-remote` bridge, which requires Node.js, and signs in through your browser.

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.apify.com/?tools=signalgrid-data/us-business-entity-kyb-verifier"
      ]
    }
  }
}
```

Example prompt: *Verify the business SHOPIFY (USA) INC. in Texas, file number 32067163983, and compare the state record with GLEIF and SEC EDGAR.*

## Pricing

$0.0035 per verification plus $0.002 per run at Standard prices (up to 1 GB of memory). See the [Actor's pricing tab](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) for current prices.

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
