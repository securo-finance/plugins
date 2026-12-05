# Composio app connections

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Composio MCP server, so they can work with Gmail, Google Drive, Google Sheets, Calendar and many other apps: find the bills and receipts in your email, log expenses to a spreadsheet, or keep statements in Drive.

It runs no code. The plugin only tells Securo where Composio's MCP server is (`connect.composio.dev`) and that it takes your consumer API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Sign in at [dashboard.composio.dev](https://dashboard.composio.dev), connect the apps you want (Gmail, Drive, Sheets...) and copy your consumer API key from the AI clients setup. Composio's free plan includes 10,000 tool calls a month, no card needed.
3. In Securo, open the Composio server under MCP servers and paste the consumer API key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

Your apps are connected on Composio's side, with their own sign-in; Securo only holds the Composio key.

## Privacy

What an agent sends through this server goes to Composio, under Composio's own terms. Your Securo data stays on your server; the agent only sends what the task needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
