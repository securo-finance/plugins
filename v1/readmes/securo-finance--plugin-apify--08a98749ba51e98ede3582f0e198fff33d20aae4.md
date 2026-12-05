# Apify web data

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Apify MCP server, so they can collect data from websites that have no API with Apify's ready-made scrapers: prices from a store, rates and fees from a bank's page, or listings you're watching.

It runs no code. The plugin only tells Securo where Apify's MCP server is (`mcp.apify.com`) and that it takes your API token; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API token at [console.apify.com/settings/integrations](https://console.apify.com/settings/integrations) (it is shown only once). Apify's free plan includes $5 of usage a month, no card needed.
3. In Securo, open the Apify server under MCP servers and paste the API token. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

Scrapers run on Apify and use your Apify credits.

## Privacy

What an agent sends through this server goes to Apify, under Apify's own terms. Your Securo data stays on your server; the agent only sends what the task needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
