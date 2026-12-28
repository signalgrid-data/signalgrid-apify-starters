# Apify MCP config for SignalGrid Data Actors

SignalGrid Data Actors are available to AI agents through **Apify's official MCP server**: https://mcp.apify.com

[`apify-mcp-config.json`](./apify-mcp-config.json) loads all five Actors as tools:

| Tool name | Run on Apify Store |
| --- | --- |
| `signalgrid-data--us-contractor-license-verifier` | https://apify.com/signalgrid-data/us-contractor-license-verifier |
| `signalgrid-data--us-business-entity-kyb-verifier` | https://apify.com/signalgrid-data/us-business-entity-kyb-verifier |
| `signalgrid-data--fmcsa-trucking-carrier-monitor` | https://apify.com/signalgrid-data/fmcsa-trucking-carrier-monitor |
| `signalgrid-data--shopify-app-store-intelligence` | https://apify.com/signalgrid-data/shopify-app-store-intelligence |
| `signalgrid-data--apple-podcasts-rss-intelligence` | https://apify.com/signalgrid-data/apple-podcasts-rss-intelligence |

## Remote setup (Streamable HTTP)

Replace `YOUR_APIFY_API_TOKEN` in `apify-mcp-config.json`. You can also sign in with OAuth by omitting the `Authorization` header, where your client supports it.

- **Claude Desktop:** Settings > Developer > Edit Config, paste the JSON, then quit and relaunch Claude Desktop.
- **Cursor:** paste into `~/.cursor/mcp.json` or the project's `.cursor/mcp.json`.

## Local stdio fallback

For clients that cannot connect to a remote URL:

```json
{
  "mcpServers": {
    "apify-signalgrid-data": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--tools",
        "signalgrid-data/us-contractor-license-verifier,signalgrid-data/us-business-entity-kyb-verifier,signalgrid-data/fmcsa-trucking-carrier-monitor,signalgrid-data/shopify-app-store-intelligence,signalgrid-data/apple-podcasts-rss-intelligence"
      ],
      "env": { "APIFY_TOKEN": "YOUR_APIFY_API_TOKEN" }
    }
  }
}
```

Docs: https://docs.apify.com/platform/integrations/mcp

*Published by **SignalGrid Data**.*
