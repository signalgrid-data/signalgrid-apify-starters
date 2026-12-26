# Clay enrichment guide: SignalGrid Data Actors

Published by **SignalGrid Data**. Use Clay's native **Run Apify Actor** enrichment to look up one row at a time.

Actors:
- US Business Entity & KYB Registry Verifier: https://apify.com/signalgrid-data/us-business-entity-kyb-verifier
- Apple Podcasts & RSS Sponsor / Podfade Intelligence: https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence

Clay docs: https://university.clay.com/docs/apify-integration-overview

## Connect Apify

1. In Clay, open **Settings > Connections**, add **Apify**, and paste your Apify API token. You can also add the account from the enrichment panel when Clay asks.
2. In a workbook table, choose **Add enrichment**, search for **Apify**, and select **Run Apify Actor**.
3. Select the Apify account, then select the Actor.
4. Paste JSON into **Input Data**. Put Clay column tokens inside the JSON without extra quotes around the token. Clay's example is a quoted key whose value is an unquoted column token.
5. Turn **auto-update** off unless you want every new row to start a paid Actor run.
6. Open the source cell on a finished row, then map fields into new columns.

Both Actors are pay-per-event. A Clay row that runs the Actor is billed by Apify for that run.

## KYB: OpenCorporates API alternative

Use this when a table already has company names and you want a registry status from the 9 public sources the Actor covers: NY, TX, CO, CT, OR, SF, Chicago, GLEIF LEI, and SEC EDGAR. It does not cover every Secretary of State.

Suggested columns: `companyName`, `state`.

Input Data for one row (replace the tokens with your column references):

```json
{
  "mode": "verify",
  "verifications": [
    { "companyName": {{companyName}}, "state": {{state}} }
  ],
  "includeGleif": true,
  "includeSec": true,
  "activeOnly": false
}
```

Keep `activeOnly` false so inactive or dissolved matches stay in the result.

Map these output fields:
- `kybStatus` (sample active value: `VERIFIED_ACTIVE`)
- `confidenceScore`
- `legalName`
- `status` (`ACTIVE`, `INACTIVE`, `DISSOLVED`, `REVOKED`, `EXPIRED`)
- `entityId`, `formationDate`, `lei`, `secCik`, `secTicker`, `sourceUrl`

Flag a row for review when `kybStatus` is not `VERIFIED_ACTIVE`. This is a screening aid from public commercial registries, not a legal KYB determination.

Search mode, if you want discovery instead of verification:

```json
{
  "mode": "search",
  "query": {{companyName}},
  "states": ["NY", "TX", "CO", "CT", "OR", "SF", "CHI"],
  "includeGleif": true,
  "includeSec": true,
  "activeOnly": false,
  "maxResultsPerSource": 5
}
```

## Podcasts: Stop pitching dead podcasts

Use this when a table has a topic, an Apple Podcast ID, or an RSS URL, and you want active, sponsor-friendly shows instead of feeds that stopped publishing.

Suggested columns: `searchTerm`, or `podcastId`.

Search input:

```json
{
  "mode": "search",
  "searchTerms": [{{searchTerm}}],
  "country": "US",
  "maxPodcasts": 10,
  "enrichRss": true,
  "includeRssContactEmail": true,
  "maxRecentEpisodes": 5,
  "podfadeThresholdDays": 90,
  "onlyActive": true,
  "onlySponsorFriendly": true
}
```

Lookup input for a known show:

```json
{
  "mode": "lookup",
  "podcastIds": [{{podcastId}}],
  "enrichRss": true,
  "includeRssContactEmail": true,
  "maxRecentEpisodes": 5,
  "podfadeThresholdDays": 90
}
```

Map these output fields:
- `title`, `publisherName`, `appleUrl`, `feedUrl`
- `isPodfaded`, `daysSinceLastEpisode`, `avgCadenceDays`, `latestEpisodeDate`
- `isActiveSponsorFriendly`, `sponsorSignals`
- `publisherRssEmail` (only when the public RSS feed publishes one)
- `recentEpisodes` (audio and transcript URLs, no per-episode fee)

Drop rows where `isPodfaded` is true before outreach. Keep rows where `isActiveSponsorFriendly` is true.

## Notes

- Do not put an Apify token in the Actor input JSON. The token belongs in the Clay Apify connection.
- Coverage limits: KYB is limited to the 9 sources above. Podcast emails are limited to contacts the publisher placed in the public RSS feed.
- n8n versions of these flows are in `n8n-workflows/kyb-entity-screening.n8n.json` and `n8n-workflows/podcast-sponsor-podfade-monitor.n8n.json`.
