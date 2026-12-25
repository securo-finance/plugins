# brapi Brazilian stocks

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the brapi MCP server, so they can look up Brazilian stocks, real estate funds (FIIs), dividends and economic indicators: what your FIIs paid this month, how a stock did this year, or where inflation stands.

It runs no code. The plugin only tells Securo where brapi's MCP server is (`brapi.dev`) and that it takes your token; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `get_stock_quote`, `get_stock_dividends`, `get_stock_historical`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create a token at [https://brapi.dev/dashboard](https://brapi.dev/dashboard): brapi's free plan includes 1,000 requests a month, no card needed.
3. In Securo, open the brapi server under MCP servers and paste the token. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

## Privacy

What an agent asks brapi through this server is sent to brapi, under brapi's own terms. Your Securo data stays on your server; the agent only sends what the question needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
