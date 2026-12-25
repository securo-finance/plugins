# Alpha Vantage markets and economy

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Alpha Vantage MCP server, so they can look up stocks, company fundamentals and economic indicators such as inflation, interest rates and GDP: put your returns next to inflation.

It runs no code. The plugin only tells Securo where Alpha Vantage's MCP server is (`mcp.alphavantage.co`) and that it takes your API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `GLOBAL_QUOTE`, `INFLATION`, `FEDERAL_FUNDS_RATE`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API key at [https://www.alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key): the key is free; the free plan allows 25 requests a day, enough for occasional questions.
3. In Securo, open the Alpha Vantage server under MCP servers and paste the API key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

## Privacy

What an agent asks Alpha Vantage through this server is sent to Alpha Vantage, under Alpha Vantage's own terms. Your Securo data stays on your server; the agent only sends what the question needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
