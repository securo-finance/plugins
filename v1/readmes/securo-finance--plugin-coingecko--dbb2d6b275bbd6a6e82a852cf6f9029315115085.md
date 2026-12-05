# CoinGecko crypto prices

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the CoinGecko MCP server, so they can check cryptocurrency prices, market data and history in any currency: what your bitcoin is worth today, or how your coins moved this year.

It runs no code. The plugin only tells Securo where CoinGecko's MCP server is (`mcp.api.coingecko.com`); Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `execute`, `search_docs`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Turn on the tools you want for an agent and ask it something. Nothing else to set up.

It uses CoinGecko's public MCP server, which needs no account or key; it shares rate limits with everyone who uses it, so a busy moment can ask you to retry.

## Privacy

What an agent asks CoinGecko through this server is sent to CoinGecko, under CoinGecko's own terms. Your Securo data stays on your server; the agent only sends what the question needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
