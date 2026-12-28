# Contractor License Verifier — Make.com HTTP Module

By **SignalGrid Data** · [Actor on Apify](https://apify.com/signalgrid-data/us-contractor-license-verifier)

Verify US contractor licenses across California (CSLB), Texas (TDLR), Washington (L&I), Oregon (CCB), Florida (DBPR), and New York City (DOB). Each verification returns a compliance pass/fail result, compliance flags, expiration details, and bond or insurance information where the registry publishes it.

## Scenario

**Trigger (schedule, webhook, or spreadsheet row) → HTTP → Make a request → Iterator → filter → Google Sheets, Slack, or CRM**

## Step-by-step setup

1. Create a scenario in Make and choose a trigger. For a first test, use a manual run with no trigger.
2. Add **HTTP → Make a request**.
3. Set the following fields:

| Field | Value |
|---|---|
| URL | `https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items` |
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

5. To process rows dynamically, use this body and replace each placeholder, keeping the surrounding double quotes, with a value mapped from the previous module:

```json
{
  "mode": "verify",
  "expiringWithinDays": 30,
  "verifications": [
    {
      "state": "<State>",
      "licenseNumber": "<License Number>"
    }
  ]
}
```

6. Open the module's advanced settings and set **Timeout** to the highest value available. Make's HTTP timeout can be shorter than Apify's 300-second synchronous limit.
7. Click **Run once**. With **Parse response** enabled, the returned JSON array is available as response data.
8. Add **Flow Control → Iterator** and map the response data array into it. If Make already splits the array into separate bundles, skip the Iterator.
9. Connect the Iterator to your destination. Useful fields:

| Field | Description |
|---|---|
| `found` | Whether a matching license was found |
| `compliancePass` | True only if the license passes the automated checks |
| `complianceFlags` | Reasons for failure or review, such as EXPIRED, NOT_FOUND, or SOURCE_UNAVAILABLE |
| `businessName` | Licensed business or licensee name |
| `status` | License status |
| `expirationDate` | License expiration date |
| `daysUntilExpiration` | Days until expiration |
| `tradeClassification` | Trade or license classification |
| `bondAmount` | Bond amount, when published |
| `bondCompany` | Surety company, when published |
| `insuranceStatus` | Insurance or workers' compensation status, when published |
| `sourceUrl` | Official source link |
| `verifiedAt` | Time of the check |

10. Add a filter on a second route for manual review: **compliancePass — Boolean — equal to false**. Connect that route to Slack or email.

## Review rules

Approve automatically only when found is true and compliancePass is true. If complianceFlags contains SOURCE_UNAVAILABLE, send the row to a manual check; it does not mean the license is missing. Review EXPIRING_SOON warnings even when compliancePass is true.

## Larger batches and timeouts

For 100 licenses or more, or if Make times out:

1. Use **HTTP → Make a request** with `POST https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/runs`, the same headers, and the same body. This starts an asynchronous run.
2. Save `data.id` and `data.defaultDatasetId` from the response.
3. Poll `GET https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60` with the Authorization header until `data.status` is `SUCCEEDED`, `FAILED`, `TIMED-OUT`, or `ABORTED`. Alternatively, configure an Apify webhook for `ACTOR.RUN.SUCCEEDED` to start a second Make scenario.
4. When successful, call `GET https://api.apify.com/v2/datasets/<defaultDatasetId>/items?clean=true` with the Authorization header.

Check for an existing run before retrying a timed-out request, because retrying starts a new billable run.

## Cost

$0.005 per verification plus $0.005 per run at Standard prices (up to 1 GB of memory). See the [Actor page](https://apify.com/signalgrid-data/us-contractor-license-verifier) for current pricing.
