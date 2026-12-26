# ExchangeRate.dev currency rates

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the ExchangeRate.dev MCP server, so they can convert between currencies and look up today's or past exchange rates: what a trip abroad cost in your currency, or how a rate moved.

It runs no code. The plugin only tells Securo where ExchangeRate.dev's MCP server is (`api.exchangerate.dev`); Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `convert`, `get_rate`, `get_range`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Turn on the tools you want for an agent and ask it something. Nothing else to set up.

It uses ExchangeRate.dev's MCP server without an account or key. Rates are indicative, not for settlement. The server also offers a `start_checkout` tool for its paid plans: leave it off unless you want it.

## Privacy

What an agent asks ExchangeRate.dev through this server is sent to ExchangeRate.dev, under ExchangeRate.dev's own terms. Your Securo data stays on your server; the agent only sends what the question needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
