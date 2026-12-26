# SignalGrid Data — Apify starter workflows

Starter n8n workflows, a Clay enrichment guide, sample outputs, and an Apify MCP config for the five public **SignalGrid Data** Actors.

Repo: https://github.com/signalgrid-data/signalgrid-apify-starters

## Actors

| Actor | What it returns | Store |
| --- | --- | --- |
| **FMCSA Trucking Carrier & Post-MOTUS Authority Monitor** | USDOT/MC lookup plus authority, out-of-service, and BMC-35 insurance-lapse delta alerts | [apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor](https://apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor) |
| **US Contractor License, Bond & Compliance Verifier (6 States)** | Normalized license, bond, and insurance checks across CA (CSLB), TX, FL, WA, OR, and NYC | [apify.com/signalgrid-data/us-contractor-license-verifier](https://apify.com/signalgrid-data/us-contractor-license-verifier) |
| **Shopify App Store Intelligence** | Catalog, pricing tiers, Built-for-Shopify badges, reviews, and price/rating delta alerts | [apify.com/signalgrid-data/shopify-app-store-intelligence](https://apify.com/signalgrid-data/shopify-app-store-intelligence) |
| **US Business Entity & KYB Registry Verifier (9 Sources)** | KYB screening across NY, TX, CO, CT, OR, SF, Chicago, GLEIF LEI, and SEC EDGAR | [apify.com/signalgrid-data/us-business-entity-kyb-verifier](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) |
| **Apple Podcasts & RSS Sponsor / Podfade Intelligence** | Podfade status, cadence, sponsor signals, public RSS email, and audio/transcript URLs ($0/episode) | [apify.com/signalgrid-data/apple-podcasts-rss-intelligence](https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence) |

## n8n workflows (`/n8n-workflows/`)

1. `fmcsa-daily-carrier-monitor.n8n.json` — Daily USDOT roster monitor. Angle: catch post-MOTUS authority and BMC-35 cancellation changes. Slack and Google Sheets.
2. `contractor-weekly-compliance-sweep.n8n.json` — Weekly contractor license and bond sweep. Angle: continuous monitoring instead of a one-time lookup. Slack and Google Sheets.
3. `shopify-competitor-alerts.n8n.json` — Daily competitor pricing, rating, and low-star review alerts. Slack and Google Sheets.
4. `kyb-entity-screening.n8n.json` — Weekly vendor screening in verify mode. Angle: **OpenCorporates API alternative** using 9 official public registries. Keeps rows whose `kybStatus` is not `VERIFIED_ACTIVE`.
5. `podcast-sponsor-podfade-monitor.n8n.json` — Weekly Apple Podcasts search. Angle: **Stop pitching dead podcasts**. Keeps active, sponsor-friendly shows and drops podfaded feeds. No per-episode fee.

Import a JSON file in n8n, then attach an HTTP Header Auth credential (header `Authorization`, value `Bearer` plus your Apify token). Replace `YOUR_SLACK_CHANNEL_ID` and `YOUR_GOOGLE_SHEET_ID`. No tokens are stored in this repo.

## Clay (`/clay/clay-enrichment-guide.md`)

How to run the KYB Verifier and the Apple Podcasts Intelligence Actor from Clay's native **Run Apify Actor** enrichment, including row-level JSON input and the fields to map.

## Apify MCP (`/mcp/apify-mcp-config.json`)

Drop `mcp/apify-mcp-config.json` into an MCP client config and replace `YOUR_APIFY_API_TOKEN` with your Apify token.

## Samples (`/samples/`)

Normalized lookup records and delta-alert payloads for FMCSA, contractor license verification, and Shopify App Store Intelligence.

---
*Published by **SignalGrid Data** · [n8n Creator Profile](https://n8n.io/creators/signalgrid-data) · [Apify Store](https://apify.com/signalgrid-data)*
