# Automated KYB Business Verification API: Secretary of State Business Lookup + GLEIF LEI & SEC EDGAR Cross-Checks

[![Run on Apify Store](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894?logo=apify&logoColor=white)](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier)
[![MCP](https://img.shields.io/badge/MCP-mcp.apify.com-6c5ce7)](https://mcp.apify.com)

Starter kit for the **US Business Entity & KYB Registry Verifier (9 Sources)** by **SignalGrid Data**:
**https://apify.com/signalgrid-data/us-business-entity-kyb-verifier**

Use it as an **automated KYB business verification API** for **B2B merchant onboarding**, vendor onboarding, and marketplace seller screening, or as an **OpenCorporates API alternative** built on official public registries. One HTTP call searches or batch-verifies US entities across nine sources and returns normalized JSON with a `kybStatus` and a `confidenceScore` (0-100).

| Code | Registry |
| --- | --- |
| `NY` | New York Department of State (DOS) |
| `TX` | Texas Comptroller / Secretary of State |
| `CO` | Colorado Secretary of State |
| `CT` | Connecticut Secretary of the State |
| `OR` | Oregon Secretary of State |
| `SF` | San Francisco registered businesses (CA) |
| `CHI` | Chicago business licenses (IL) |
| `GLEIF` | GLEIF Legal Entity Identifier (LEI) registry |
| `SEC` | SEC EDGAR public issuers (CIK, ticker) |

**Scope, stated plainly:** this Actor checks public business registries. It does **not** screen OFAC, sanctions, PEP, or adverse-media lists, and it covers the nine sources above rather than every US Secretary of State. Pair it with a dedicated sanctions-screening provider if your KYB policy requires one. It is a screening aid, not a legal KYB determination. Not affiliated with any Secretary of State, GLEIF, or the SEC.

## Files in this folder

| File | What it is |
| --- | --- |
| [`verify_kyb.py`](./verify_kyb.py) | Runnable Python script (standard library only) for batch verify mode or search mode |
| [`make-blueprint.json`](./make-blueprint.json) | Make.com blueprint: vendor list in Google Sheets (or a CRM export), HTTP call to Apify, verified vs. review routing, Slack review alerts |

## Input

Batch KYB verification (`mode: "verify"`):

```json
{
  "mode": "verify",
  "verifications": [
    { "companyName": "Stripe", "state": "NY" },
    { "companyName": "Apple Inc", "ticker": "AAPL" },
    { "companyName": "Shopify", "state": "TX" }
  ],
  "includeGleif": true,
  "includeSec": true,
  "activeOnly": false
}
```

Registry search (`mode: "search"`, the default):

```json
{
  "mode": "search",
  "query": "Stripe",
  "states": ["NY", "TX", "CO", "CT", "OR", "SF", "CHI"],
  "includeGleif": true,
  "includeSec": true,
  "activeOnly": true,
  "maxResultsPerSource": 10
}
```

Other inputs: `queries` (multiple names), `formedAfter` (YYYY-MM-DD, for newly formed entities), `deltaMode` and `snapshotStoreName` (emit only new entities or status / federal-ID changes on scheduled runs). Keep `activeOnly` false in verify mode so inactive or dissolved matches are still returned.

## Output fields

`recordType`, `source`, `jurisdiction`, `entityId`, `legalName`, `dbaName`, `entityType`, `status`, `rawStatus`, `formationDate`, `expirationDate`, `city`, `state`, `postalCode`, `country`, `county`, `lei`, `secCik`, `secTicker`, `sourceUrl`, `query`, `matchScore`, `kybStatus`, `confidenceScore`, `deltaStatus`, `scrapedAt`, `sourceTimestamp`.

`kybStatus` values: `VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`, `FEDERAL_ONLY` (matched only in GLEIF or SEC EDGAR), `UNVERIFIED`. Flag anything other than `VERIFIED_ACTIVE` for review.

Sample verification output:

```json
{
  "recordType": "kyb-verification",
  "query": "Stripe",
  "kybStatus": "VERIFIED_ACTIVE",
  "confidenceScore": 95,
  "source": "NY",
  "jurisdiction": "Delaware",
  "legalName": "STRIPE, INC.",
  "status": "ACTIVE",
  "formationDate": "2013-06-05",
  "state": "NY",
  "lei": "549300CLHGIPTCYHQ143",
  "sourcesChecked": ["NY", "GLEIF", "SEC"]
}
```

## Pricing (pay per event)

| Event | Price |
| --- | --- |
| Actor start | $0.002 per run |
| `kyb-verification` (verify mode) | $0.0035 each ($3.50 / 1,000), down to $0.0018 on Gold |
| `entity-record` (search mode) | $0.0018 each ($1.80 / 1,000), down to $0.0010 on Gold |

## curl

```bash
export APIFY_TOKEN="YOUR_APIFY_API_TOKEN"

curl -X POST \
  "https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "verify",
    "verifications": [
      { "companyName": "Stripe", "state": "NY" },
      { "companyName": "Shopify", "state": "TX" }
    ],
    "includeGleif": true,
    "includeSec": true,
    "activeOnly": false
  }'
```

The sync endpoint returns dataset items directly. Runs longer than 300 seconds return HTTP 408; for large batches use `POST /v2/acts/signalgrid-data~us-business-entity-kyb-verifier/runs` and read the dataset afterwards.

## Python

```bash
export APIFY_TOKEN="YOUR_APIFY_API_TOKEN"
python3 verify_kyb.py "Stripe|NY" "Shopify|TX" "Apple Inc"
python3 verify_kyb.py --csv vendors.csv --out kyb-results.json   # CSV columns: companyName,state
python3 verify_kyb.py --search "Acme LLC"
```

Inline version:

```python
import json, os, urllib.request

req = urllib.request.Request(
    "https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items?timeout=300",
    data=json.dumps({
        "mode": "verify",
        "verifications": [{"companyName": "Stripe", "state": "NY"}],
        "includeGleif": True,
        "includeSec": True,
        "activeOnly": False,
    }).encode(),
    headers={
        "Authorization": f"Bearer {os.environ['APIFY_TOKEN']}",
        "Content-Type": "application/json",
    },
    method="POST",
)
with urllib.request.urlopen(req, timeout=320) as resp:
    for row in json.load(resp):
        print(row["query"], row["kybStatus"], row["confidenceScore"], row.get("legalName"))
```

## Node.js

```js
const res = await fetch(
  "https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items?timeout=300",
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.APIFY_TOKEN}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      mode: "verify",
      verifications: [
        { companyName: "Stripe", state: "NY" },
        { companyName: "Shopify", state: "TX" },
      ],
      includeGleif: true,
      includeSec: true,
      activeOnly: false,
    }),
  }
);
if (!res.ok) throw new Error(`Apify HTTP ${res.status}`);
const rows = await res.json();
for (const r of rows) {
  const review = r.kybStatus !== "VERIFIED_ACTIVE" ? "REVIEW" : "OK";
  console.log(review, r.query, r.kybStatus, r.confidenceScore, r.legalName, r.lei ?? "");
}
```

## Clay: HTTP API enrichment table recipe

Table columns: `companyName`, `state`.

1. Choose **Add enrichment** and pick **HTTP API**.
2. Method **POST**, endpoint:
   `https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items?timeout=300`
3. Headers: `Authorization: Bearer YOUR_APIFY_API_TOKEN` and `Content-Type: application/json`.
4. Body (insert column tokens with Clay's column picker):

```json
{
  "mode": "verify",
  "verifications": [
    { "companyName": "{{companyName}}", "state": "{{state}}" }
  ],
  "includeGleif": true,
  "includeSec": true,
  "activeOnly": false
}
```

5. The response is a JSON array. Map `[0].kybStatus`, `[0].confidenceScore`, `[0].legalName`, `[0].status`, `[0].entityId`, `[0].formationDate`, `[0].lei`, `[0].secCik`, `[0].secTicker`, and `[0].sourceUrl`.
6. Add a formula column: review when `kybStatus` is not `VERIFIED_ACTIVE`.
7. Keep auto-run off until one row has been tested; each row starts a paid Actor run.

Clay's native **Run Apify Actor** enrichment also works with the same JSON. Full steps: [`../../clay/clay-enrichment-guide.md`](../../clay/clay-enrichment-guide.md).

## Make.com: HTTP module recipe

Import [`make-blueprint.json`](./make-blueprint.json) (Make: **Create a new scenario > ... > Import Blueprint**), or build it:

1. **Google Sheets > Search Rows** on a `Vendors` sheet with headers `companyName` (A) and `state` (B). A CRM export saved to Sheets works the same way.
2. **HTTP > Make a request**: POST to the sync endpoint above with header `Authorization: Bearer YOUR_APIFY_API_TOKEN`, Raw JSON body:

   ```json
   {"mode":"verify","verifications":[{"companyName":"{{1.`0`}}","state":"{{1.`1`}}"}],"includeGleif":true,"includeSec":true,"activeOnly":false}
   ```

   Turn on **Parse response**.
3. **Iterator** over the response array.
4. **Router**:
   - `kybStatus` = `VERIFIED_ACTIVE`: **Google Sheets > Update a Row** with the verification fields.
   - anything else (`VERIFIED_INACTIVE`, `FEDERAL_ONLY`, `UNVERIFIED`): update the row and send a Slack review alert.
5. Replace `YOUR_GOOGLE_SHEET_ID`, `YOUR_APIFY_API_TOKEN`, and the Slack webhook URL `https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK`, and reconnect Google Sheets after import.
6. To write results into HubSpot, Salesforce, or another CRM instead of Sheets, replace the Update a Row modules with that CRM's update module.

The blueprint has not been imported into a live Make account from this repo; check the route filters after import.

## Claude Desktop / Cursor: Apify MCP setup

SignalGrid Actors run through Apify's official MCP server, `https://mcp.apify.com`.

Remote (clients that support Streamable HTTP URLs):

```json
{
  "mcpServers": {
    "signalgrid-kyb": {
      "url": "https://mcp.apify.com?tools=signalgrid-data/us-business-entity-kyb-verifier",
      "headers": { "Authorization": "Bearer YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

Local stdio (for clients that need a command, for example older Claude Desktop builds):

```json
{
  "mcpServers": {
    "signalgrid-kyb": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server", "--tools", "signalgrid-data/us-business-entity-kyb-verifier"],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

- **Claude Desktop:** Settings > Developer > Edit Config, paste, then fully quit and relaunch.
- **Cursor:** add the same block to `~/.cursor/mcp.json` (or the project `.cursor/mcp.json`).

The Actor is exposed as the tool `signalgrid-data--us-business-entity-kyb-verifier`. Example prompt: *"Run a KYB check on Shopify in Texas and Stripe in New York, and list any that are not VERIFIED_ACTIVE."*

All five SignalGrid Actors in one MCP config: [`../../mcp/apify-mcp-config.json`](../../mcp/apify-mcp-config.json).

## Related

- Weekly KYB screening workflow for n8n: [`../../n8n-workflows/kyb-entity-screening.n8n.json`](../../n8n-workflows/kyb-entity-screening.n8n.json)
- Contractor license verification starter: [`../us-contractor-license-verifier/`](../us-contractor-license-verifier/)

---
*Published by **SignalGrid Data** · [Apify Store profile](https://apify.com/signalgrid-data)*

*For general organization and estimation purposes only; not tax, legal, or accounting advice.*
