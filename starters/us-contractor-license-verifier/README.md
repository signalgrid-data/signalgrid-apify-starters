# Verify US Contractor License API: CA CSLB, TX TDLR, FL DBPR, WA, OR & NYC Lookup Automation

[![Run on Apify Store](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894?logo=apify&logoColor=white)](https://apify.com/signalgrid-data/us-contractor-license-verifier)
[![MCP](https://img.shields.io/badge/MCP-mcp.apify.com-6c5ce7)](https://mcp.apify.com)

Starter kit for the **US Contractor License, Bond & Compliance Verifier (6 States)** by **SignalGrid Data**:
**https://apify.com/signalgrid-data/us-contractor-license-verifier**

Use it as a **contractor license verification API** for **vendor onboarding compliance**, subcontractor pre-qualification, insurtech and surety pre-bind checks, and home-services marketplace vetting. One HTTP call returns normalized pass/fail JSON from six official public registries:

| Code | Registry | Bond / insurance fields |
| --- | --- | --- |
| `CA` | California Contractors State License Board (**CSLB**) | Contractor bond amount, surety company, workers' comp status |
| `TX` | Texas Department of Licensing and Regulation (**TDLR**) | Not published by source |
| `FL` | Florida Department of Business & Professional Regulation (**DBPR**) | Not published by source |
| `WA` | Washington State Department of Labor & Industries (L&I) | Not published by source |
| `OR` | Oregon Construction Contractors Board (CCB) | Bond amount, surety company, liability insurance |
| `NYC` | NYC Department of Buildings (DOB) | Not published by source |

Not affiliated with CSLB, TDLR, DBPR, or any state agency. Results come from official public registry pages and open-data feeds.

## Files in this folder

| File | What it is |
| --- | --- |
| [`verify_contractors.py`](./verify_contractors.py) | Runnable Python script (standard library only) that calls the Apify sync endpoint |
| [`make-blueprint.json`](./make-blueprint.json) | Make.com blueprint: Google Sheets roster, HTTP call to Apify, pass / manual-check / fail routing, Slack alerts |

## Input (verify mode)

```json
{
  "mode": "verify",
  "expiringWithinDays": 30,
  "verifications": [
    { "state": "CA", "licenseNumber": "1100000" },
    { "state": "OR", "licenseNumber": "100215" },
    { "state": "WA", "businessName": "CONSTRUCTION" }
  ]
}
```

- `mode`: `verify` for batch pass/fail checks, or `feed` for multi-state search, expiring-license discovery, and delta monitoring.
- Each `verifications` item needs `state` (`CA`, `TX`, `FL`, `WA`, `OR`, `NYC`) plus `licenseNumber` or `businessName`.
- `feed` mode options: `states`, `tradeKeyword`, `statusFilter` (`all`, `active`, `expiring_soon`), `expiringWithinDays`, `issuedSinceDays`, `maxRecordsPerState`, `deltaMode`, `snapshotStoreName`.

## Output fields

`recordType`, `state`, `licenseNumber`, `businessName`, `found`, `compliancePass`, `complianceFlags`, `status`, `isActive`, `issueDate`, `expirationDate`, `daysUntilExpiration`, `tradeClassification`, `bondAmount`, `bondCompany`, `insuranceStatus`, `city`, `county`, `postalCode`, `sourceAgency`, `sourceUrl`, `verifiedAt`.

`complianceFlags` values include `INACTIVE_STATUS`, `EXPIRED`, `EXPIRING_SOON`, `BOND_MISSING`, `BOND_EXPIRED`, `INSURANCE_MISSING`, `INSURANCE_EXPIRED`, `NOT_FOUND`, and `SOURCE_UNAVAILABLE`.

> **Florida note:** DBPR can block cloud datacenter IPs. When that happens the Florida row comes back with `status: "SOURCE_UNAVAILABLE"` and `complianceFlags: ["SOURCE_UNAVAILABLE"]`. Treat it as a manual check, not a failed or missing license.

Sample output:

```json
{
  "recordType": "compliance_verification",
  "found": true,
  "compliancePass": true,
  "complianceFlags": [],
  "state": "CA",
  "licenseNumber": "1100000",
  "businessName": "UNDERWOOD CONSTRUCTION",
  "status": "ACTIVE",
  "expirationDate": "2028-12-31",
  "tradeClassification": "B - GENERAL BUILDING",
  "bondAmount": 25000,
  "bondCompany": "MERCHANTS BONDING COMPANY (MUTUAL)",
  "insuranceStatus": "EXEMPT (No Employees Certified)",
  "sourceAgency": "California Contractors State License Board (CSLB)",
  "sourceUrl": "https://www.cslb.ca.gov/OnlineServices/CheckLicenseII/LicenseDetail.aspx?LicNum=1100000"
}
```

## Pricing (pay per event)

| Event | Price |
| --- | --- |
| Actor start | $0.005 per run |
| `compliance-verification` (verify mode) | $0.005 each ($5.00 / 1,000), lower on higher Apify plans |
| `license-record` (feed mode) | $0.003 each ($3.00 / 1,000), lower on higher Apify plans |

## curl

```bash
export APIFY_TOKEN="YOUR_APIFY_API_TOKEN"

curl -X POST \
  "https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "verify",
    "expiringWithinDays": 30,
    "verifications": [
      { "state": "CA", "licenseNumber": "1100000" },
      { "state": "TX", "licenseNumber": "YOUR_TX_LICENSE" }
    ]
  }'
```

The sync endpoint returns the dataset items directly. If the run takes longer than 300 seconds it returns HTTP 408; for large batches start the Actor asynchronously with `POST /v2/acts/signalgrid-data~us-contractor-license-verifier/runs` and read the dataset afterwards.

## Python

```bash
export APIFY_TOKEN="YOUR_APIFY_API_TOKEN"
python3 verify_contractors.py CA:1100000 OR:100215
python3 verify_contractors.py --csv roster.csv --out results.json   # CSV columns: state,licenseNumber,businessName
```

Inline version:

```python
import json, os, urllib.request

req = urllib.request.Request(
    "https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items?timeout=300",
    data=json.dumps({
        "mode": "verify",
        "verifications": [{"state": "CA", "licenseNumber": "1100000"}],
    }).encode(),
    headers={
        "Authorization": f"Bearer {os.environ['APIFY_TOKEN']}",
        "Content-Type": "application/json",
    },
    method="POST",
)
with urllib.request.urlopen(req, timeout=320) as resp:
    for row in json.load(resp):
        print(row["state"], row["licenseNumber"], row["compliancePass"], row["complianceFlags"])
```

Or with the official client: `pip install apify-client`, then `ApifyClient(os.environ["APIFY_TOKEN"]).actor("signalgrid-data/us-contractor-license-verifier").call(run_input={...})`.

## Node.js

```js
const res = await fetch(
  "https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items?timeout=300",
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.APIFY_TOKEN}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      mode: "verify",
      expiringWithinDays: 30,
      verifications: [
        { state: "CA", licenseNumber: "1100000" },
        { state: "FL", licenseNumber: "CBC006231" },
      ],
    }),
  }
);
if (!res.ok) throw new Error(`Apify HTTP ${res.status}`);
const rows = await res.json();
for (const r of rows) {
  console.log(r.state, r.licenseNumber, r.businessName, r.compliancePass ? "PASS" : "FAIL", r.complianceFlags);
}
```

## Clay: HTTP API enrichment

1. In a Clay table with columns `state` and `licenseNumber`, choose **Add enrichment** and pick **HTTP API**.
2. Method **POST**, endpoint:
   `https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items?timeout=300`
3. Headers: `Authorization: Bearer YOUR_APIFY_API_TOKEN` and `Content-Type: application/json`.
4. Body (insert the column tokens from Clay's column picker):

```json
{
  "mode": "verify",
  "expiringWithinDays": 30,
  "verifications": [
    { "state": "{{state}}", "licenseNumber": "{{licenseNumber}}" }
  ]
}
```

5. The response is a JSON array. Map `[0].compliancePass`, `[0].status`, `[0].complianceFlags`, `[0].expirationDate`, `[0].bondAmount`, `[0].insuranceStatus`, and `[0].sourceUrl` into columns.
6. Keep auto-run off until you have tested one row, because each row starts a paid Actor run.

Alternative: Clay's native **Run Apify Actor** enrichment (connect Apify under Settings > Connections) with the same JSON input. See [`../../clay/clay-enrichment-guide.md`](../../clay/clay-enrichment-guide.md).

## Make.com: HTTP module recipe

Import [`make-blueprint.json`](./make-blueprint.json) (Make: **Create a new scenario > ... > Import Blueprint**), or build it:

1. **Google Sheets > Search Rows** on a `Contractors` sheet with headers `state` (A), `licenseNumber` (B), `businessName` (C), and result columns D onward.
2. **HTTP > Make a request**: POST to the sync endpoint above. Header `Authorization: Bearer YOUR_APIFY_API_TOKEN`. Body type Raw, JSON:

   ```json
   {"mode":"verify","expiringWithinDays":30,"verifications":[{"state":"{{1.`0`}}","licenseNumber":"{{1.`1`}}","businessName":"{{1.`2`}}"}]}
   ```
   Turn on **Parse response**.
3. **Iterator** over the response array.
4. **Router** with three routes:
   - `compliancePass` = true: **Google Sheets > Update a Row** with the result.
   - `status` = `SOURCE_UNAVAILABLE`: update the row and post a Slack "manual check" message.
   - otherwise: update the row and post a Slack compliance-fail alert.
5. Replace `YOUR_GOOGLE_SHEET_ID`, `YOUR_APIFY_API_TOKEN`, and the Slack webhook URL `https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK`, and reconnect Google Sheets after import.

The blueprint has not been imported into a live Make account from this repo; check the route filters after import.

## Claude Desktop / Cursor: Apify MCP setup

SignalGrid Actors run through Apify's official MCP server, `https://mcp.apify.com`.

Remote (clients that support Streamable HTTP URLs):

```json
{
  "mcpServers": {
    "signalgrid-contractor-license": {
      "url": "https://mcp.apify.com?tools=signalgrid-data/us-contractor-license-verifier",
      "headers": { "Authorization": "Bearer YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

Local stdio (for clients that need a command, for example older Claude Desktop builds):

```json
{
  "mcpServers": {
    "signalgrid-contractor-license": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server", "--tools", "signalgrid-data/us-contractor-license-verifier"],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

- **Claude Desktop:** Settings > Developer > Edit Config, paste, then fully quit and relaunch.
- **Cursor:** add the same block to `~/.cursor/mcp.json` (or the project `.cursor/mcp.json`).

The Actor is exposed as the tool `signalgrid-data--us-contractor-license-verifier`. Example prompt: *"Verify California CSLB license 1100000 and Oregon CCB license 100215, and tell me which ones fail compliance and why."*

All five SignalGrid Actors in one MCP config: [`../../mcp/apify-mcp-config.json`](../../mcp/apify-mcp-config.json).

## Related

- Weekly sweep workflow for n8n: [`../../n8n-workflows/contractor-weekly-compliance-sweep.n8n.json`](../../n8n-workflows/contractor-weekly-compliance-sweep.n8n.json)
- KYB business verification starter: [`../us-business-entity-kyb-verifier/`](../us-business-entity-kyb-verifier/)

---
*Published by **SignalGrid Data** · [Apify Store profile](https://apify.com/signalgrid-data)*

*For general organization and estimation purposes only; not tax, legal, or accounting advice.*
