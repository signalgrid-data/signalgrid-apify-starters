# US Business Entity KYB Verifier — Make.com HTTP Module

By **SignalGrid Data** · [Actor on Apify](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier)

Enrich B2B company records with US business registration data from New York, Texas, Colorado, Connecticut, Oregon, San Francisco, and Chicago, cross-checked against GLEIF LEI and SEC EDGAR. Use it as a US-focused OpenCorporates alternative for vendor onboarding and CRM enrichment.

## Scenario

**Trigger (schedule, webhook, or spreadsheet row) → HTTP → Make a request → Iterator → filter → Google Sheets, Slack, or CRM**

## Step-by-step setup

1. Create a scenario in Make and choose a trigger. For a first test, use a manual run with no trigger.
2. Add **HTTP → Make a request**.
3. Set the following fields:

| Field | Value |
|---|---|
| URL | `https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/run-sync-get-dataset-items` |
| Method | `POST` |
| Headers | Name: `Authorization`, Value: `Bearer YOUR_APIFY_TOKEN` |
| Additional header | Name: `Content-Type`, Value: `application/json` |
| Body type | **Raw** |
| Content type | **JSON (application/json)** |
| Request content | The JSON below |
| Parse response | **Yes** |
| Stop an error when | Enable evaluation of HTTP errors if your module version offers this option, so failed requests do not continue as successful data |

Use a Make connection or another protected credential option for the token if available. Do not share a blueprint that contains your token.

4. For the first test, paste this fixed input into **Request content**:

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

5. To process rows dynamically, use this body and replace each placeholder, keeping the surrounding double quotes, with a value mapped from the previous module:

```json
{
  "mode": "verify",
  "verifications": [
    {
      "companyName": "<Company Name>",
      "state": "<State>"
    }
  ],
  "includeGleif": true,
  "includeSec": true,
  "deltaMode": false
}
```

6. Open the module's advanced settings and set **Timeout** to the highest value available. Make's HTTP timeout can be shorter than Apify's 300-second synchronous limit.
7. Click **Run once**. With **Parse response** enabled, the returned JSON array is available as response data.
8. Add **Flow Control → Iterator** and map the response data array into it. If Make already splits the array into separate bundles, skip the Iterator.
9. Connect the Iterator to your destination. Useful fields:

| Field | Description |
|---|---|
| `kybStatus` | VERIFIED_ACTIVE, VERIFIED_INACTIVE, FEDERAL_ONLY, or UNVERIFIED |
| `confidenceScore` | Automated confidence score from 0 to 100 |
| `legalName` | Matched legal entity name |
| `entityId` | Registry entity or file number |
| `entityType` | Entity type |
| `status` | Normalized registration status |
| `formationDate` | Formation date |
| `source` | Registry that supplied the primary record |
| `lei` | GLEIF Legal Entity Identifier, if matched |
| `secCik` | SEC CIK, if matched |
| `secTicker` | SEC ticker, if matched |
| `gleifMatch.legalName` | Name on the GLEIF record; compare with legalName |
| `secMatch.legalName` | Name on the SEC record; compare with legalName |
| `sourceUrl` | Official source link |
| `sourceTimestamp` | Record timestamp |

10. Add a filter on a second route for manual review: **kybStatus — Text — not equal to VERIFIED_ACTIVE**. Connect that route to Slack or email.

## Review rules

Send rows to manual review when kybStatus is not VERIFIED_ACTIVE. Compare legalName with the input company and with gleifMatch.legalName and secMatch.legalName. GLEIF and SEC matches are retrieved separately and can refer to a different or related entity. For a more precise lookup, add fileNumber, lei, or ticker to the verification object.

## Larger batches and timeouts

For 100 companies or more, or if Make times out:

1. Use **HTTP → Make a request** with `POST https://api.apify.com/v2/acts/signalgrid-data~us-business-entity-kyb-verifier/runs`, the same headers, and the same body. This starts an asynchronous run.
2. Save `data.id` and `data.defaultDatasetId` from the response.
3. Poll `GET https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60` with the Authorization header until `data.status` is `SUCCEEDED`, `FAILED`, `TIMED-OUT`, or `ABORTED`. Alternatively, configure an Apify webhook for `ACTOR.RUN.SUCCEEDED` to start a second Make scenario.
4. When successful, call `GET https://api.apify.com/v2/datasets/<defaultDatasetId>/items?clean=true` with the Authorization header.

Check for an existing run before retrying a timed-out request, because retrying starts a new billable run.

## Cost

$0.0035 per verification plus $0.002 per run at Standard prices (up to 1 GB of memory). See the [Actor page](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) for current pricing.
