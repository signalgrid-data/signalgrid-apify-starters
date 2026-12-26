# SignalGrid Data — Apify Store Starters, n8n Workflows & MCP Snippets

Ready-to-import **n8n automation workflows**, **Apify MCP server configs** (Claude Desktop, Cursor, Windsurf), and **sample JSON outputs** for all 5 live [SignalGrid Data](https://apify.com/signalgrid-data) Pay-Per-Event Actors on the Apify Store.

## Live Apify Store Actors

| Actor | Best For | Apify Store URL |
| --- | --- | --- |
| **FMCSA Trucking Carrier & Post-MOTUS Authority Monitor** | Dual-source (DOT Socrata + SAFER) USDOT/MC carrier lookup & authority/OOS/BMC-35 insurance-lapse delta alerts | [apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor](https://apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor) |
| **US Contractor License, Bond & Compliance Verifier (6 States)** | Normalized JSON verification across CA (CSLB), TX, FL, WA, OR, and NYC with bond, insurance & expiring-license feeds | [apify.com/signalgrid-data/us-contractor-license-verifier](https://apify.com/signalgrid-data/us-contractor-license-verifier) |
| **Shopify App Store Intelligence** | Unified 29k+ app catalog, structured pricing tiers, Built-for-Shopify badges, newest reviews & price/rating delta alerts | [apify.com/signalgrid-data/shopify-app-store-intelligence](https://apify.com/signalgrid-data/shopify-app-store-intelligence) |
| **US Business Entity & KYB Registry Verifier (9 Sources)** | Pure-HTTP KYB across NY, TX, CO, CT, OR, SF, Chicago, GLEIF LEI & SEC EDGAR | [apify.com/signalgrid-data/us-business-entity-kyb-verifier](https://apify.com/signalgrid-data/us-business-entity-kyb-verifier) |
| **Apple Podcasts & RSS Sponsor / Podfade Intelligence** | Podfade status, cadence, sponsor signals, public RSS email & audio/transcript URLs ($0/episode) | [apify.com/signalgrid-data/apple-podcasts-rss-intelligence](https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence) |

## Included n8n Workflow Templates (`/n8n-workflows/`)
1. `fmcsa-daily-carrier-monitor.n8n.json` — Daily USDOT roster monitor -> authority/OOS/BMC-35 delta alerts to Slack & Google Sheets.
2. `contractor-weekly-compliance-sweep.n8n.json` — Weekly contractor license & bond verification sweep -> Slack & Google Sheets.
3. `shopify-competitor-alerts.n8n.json` — Daily Shopify App Store competitor pricing, rating & low-star review alerts -> Slack & Google Sheets.

## Connect via Apify MCP (`/mcp/apify-mcp-config.json`)
Drop `mcp/apify-mcp-config.json` into your MCP client config (replace `YOUR_APIFY_API_TOKEN` with your Apify personal API token) to give AI agents direct structured lookup & monitoring access to all 5 Actors.

## Sample JSON Outputs (`/samples/`)
Real normalized lookup records and webhook-ready delta alert payloads for FMCSA, Contractor License Verification, and Shopify App Store Intelligence.

---
*Published by **SignalGrid Data** · [n8n Creator Profile](https://n8n.io/creators/signalgrid-data) · [Apify Store](https://apify.com/signalgrid-data)*
