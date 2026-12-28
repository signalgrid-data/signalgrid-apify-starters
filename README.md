# SignalGrid Data: Apify starter workflows, Clay, Make & MCP quickstarts

[![Apify Store](https://img.shields.io/badge/SignalGrid%20Data-Apify%20Store-00b894?logo=apify&logoColor=white)](https://apify.com/signalgrid-data)

Starter n8n workflows, Make.com blueprints, Python scripts, Clay enrichment guides, sample outputs, and an Apify MCP config for the five public **SignalGrid Data** Actors on Apify Store.

Repo: https://github.com/signalgrid-data/signalgrid-apify-starters

## Run on Apify Store

| Actor | Use it for | Run |
| --- | --- | --- |
| **US Contractor License, Bond & Compliance Verifier (6 States)** | Verify US contractor license API; CA CSLB, TX TDLR, FL DBPR, WA L&I, OR CCB, NYC DOB license lookup automation; vendor onboarding compliance | [![Run](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894)](https://apify.com/signalgrid-data/us-contractor-license-verifier) |
| **US Business Entity & KYB Registry Verifier (9 Sources)** | Automated KYB business verification API; Secretary of State business lookup (NY, TX, CO, CT, OR) plus GLEIF LEI and SEC EDGAR; B2B merchant onboarding; OpenCorporates API alternative | [![Run](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894)](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) |
| **FMCSA Trucking Carrier & Post-MOTUS Authority Monitor** | USDOT/MC lookup plus authority, out-of-service, and BMC-35 insurance-lapse delta alerts | [![Run](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894)](https://apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor) |
| **Shopify App Store Intelligence** | Catalog, pricing tiers, Built-for-Shopify badges, reviews, and price/rating delta alerts | [![Run](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894)](https://apify.com/signalgrid-data/shopify-app-store-intelligence) |
| **Apple Podcasts & RSS Sponsor / Podfade Intelligence** | Podfade status, cadence, sponsor signals, public RSS email, and audio/transcript URLs | [![Run](https://img.shields.io/badge/Run%20on-Apify%20Store-00b894)](https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence) |

Direct links:
- https://apify.com/signalgrid-data/us-contractor-license-verifier
- https://apify.com/signalgrid-data/us-business-entity-kyb-verifier
- https://apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor
- https://apify.com/signalgrid-data/shopify-app-store-intelligence
- https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence

## SEO starter kits (`/starters/`)

### [Contractor license verification](./starters/us-contractor-license-verifier/)
- [`README.md`](./starters/us-contractor-license-verifier/README.md): copy-paste curl, Python, Node.js, Clay HTTP API enrichment, Make.com HTTP module recipe, and Claude Desktop / Cursor MCP setup.
- [`verify_contractors.py`](./starters/us-contractor-license-verifier/verify_contractors.py): batch-verify `STATE:LICENSE` pairs or a CSV roster. Reads `APIFY_TOKEN` from the environment.
- [`make-blueprint.json`](./starters/us-contractor-license-verifier/make-blueprint.json): Google Sheets roster, HTTP call to Apify, pass / manual-check / fail routing, Slack alerts.

### [KYB business verification](./starters/us-business-entity-kyb-verifier/)
- [`README.md`](./starters/us-business-entity-kyb-verifier/README.md): copy-paste curl, Python, Node.js, Clay HTTP API table recipe, Make.com HTTP module recipe, and Claude Desktop / Cursor MCP setup.
- [`verify_kyb.py`](./starters/us-business-entity-kyb-verifier/verify_kyb.py): batch KYB verify or registry search. Reads `APIFY_TOKEN` from the environment.
- [`make-blueprint.json`](./starters/us-business-entity-kyb-verifier/make-blueprint.json): vendor list in Sheets, HTTP call to Apify, verified vs. review routing, Slack review alerts.

The KYB Actor checks public business registries (NY, TX, CO, CT, OR, SF, Chicago, GLEIF, SEC EDGAR). It does not screen OFAC or other sanctions lists.

## Quickstart: call any Actor over HTTP

```bash
export APIFY_TOKEN="YOUR_APIFY_API_TOKEN"
curl -X POST \
  "https://api.apify.com/v2/acts/signalgrid-data~us-contractor-license-verifier/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode":"verify","verifications":[{"state":"CA","licenseNumber":"1100000"}]}'
```

Swap the Actor name for `us-business-entity-kyb-verifier`, `fmcsa-trucking-carrier-monitor`, `shopify-app-store-intelligence`, or `apple-podcasts-rss-intelligence`. The API path uses `~` between the username and the Actor name; Store URLs use `/`.

## n8n workflows (`/n8n-workflows/`)

1. `fmcsa-daily-carrier-monitor.n8n.json`: Daily USDOT roster monitor. Angle: catch post-MOTUS authority and BMC-35 cancellation changes. Slack and Google Sheets.
2. `contractor-weekly-compliance-sweep.n8n.json`: Weekly contractor license and bond sweep. Angle: continuous monitoring instead of a one-time lookup. Slack and Google Sheets.
3. `shopify-competitor-alerts.n8n.json`: Daily competitor pricing, rating, and low-star review alerts. Slack and Google Sheets.
4. `kyb-entity-screening.n8n.json`: Weekly vendor screening in verify mode. Angle: **OpenCorporates API alternative** using 9 official public registries. Keeps rows whose `kybStatus` is not `VERIFIED_ACTIVE`.
5. `podcast-sponsor-podfade-monitor.n8n.json`: Weekly Apple Podcasts search. Angle: **Stop pitching dead podcasts**. Keeps active, sponsor-friendly shows and drops podfaded feeds.

Import a JSON file in n8n, then attach an HTTP Header Auth credential (header `Authorization`, value `Bearer` plus your Apify token). Replace `YOUR_SLACK_CHANNEL_ID` and `YOUR_GOOGLE_SHEET_ID`. No tokens are stored in this repo.

## Clay (`/clay/clay-enrichment-guide.md`)

How to run the KYB Verifier and the Apple Podcasts Intelligence Actor from Clay's native **Run Apify Actor** enrichment, including row-level JSON input and the fields to map. The contractor and KYB starter READMEs also show Clay's **HTTP API** enrichment calling the Apify sync endpoint.

## Make (`/starters/*/make-blueprint.json`)

Import a blueprint from Make's scenario menu (**Import Blueprint**), reconnect Google Sheets, and replace the placeholder Apify token, Sheet ID, and Slack webhook URL.

## Apify MCP (`/mcp/apify-mcp-config.json`)

All five Actors are exposed as MCP tools through Apify's official MCP server (`https://mcp.apify.com`). Drop [`mcp/apify-mcp-config.json`](./mcp/apify-mcp-config.json) into Claude Desktop, Cursor, or another MCP client and replace `YOUR_APIFY_API_TOKEN` with your Apify token. Setup notes: [`mcp/README.md`](./mcp/README.md).

## Samples (`/samples/`)

Normalized lookup records and delta-alert payloads for FMCSA, contractor license verification, and Shopify App Store Intelligence.

---
*Published by **SignalGrid Data** · [Apify Store](https://apify.com/signalgrid-data) · [n8n Creator Profile](https://n8n.io/creators/signalgrid-data)*

*For general organization and estimation purposes only; not tax, legal, or accounting advice.*
