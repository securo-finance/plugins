# TickerLayer market quotes

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the TickerLayer MCP server, so they can check quotes and history for US and global stocks, ETFs, indices, commodities, bond yields and currencies: how your holdings abroad are doing.

It runs no code. The plugin only tells Securo where TickerLayer's MCP server is (`mcp.tickerlayer.com`) and that it takes your API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `get_quote`, `get_history`, `get_bond_yield`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API key at [https://tickerlayer.com/dashboard](https://tickerlayer.com/dashboard): TickerLayer's free plan includes 3,000 requests every 30 days.
3. In Securo, open the TickerLayer server under MCP servers and paste the API key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

## Privacy

What an agent asks TickerLayer through this server is sent to TickerLayer, under TickerLayer's own terms. Your Securo data stays on your server; the agent only sends what the question needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
