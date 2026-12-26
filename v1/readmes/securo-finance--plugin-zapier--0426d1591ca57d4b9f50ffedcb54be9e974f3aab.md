# Zapier app actions

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Zapier MCP server, so they can act in the apps you pick on Zapier, such as Gmail, Google Sheets, Google Drive and Calendar: find bills in your email, add a row to your budget sheet, or set a reminder for a due date.

It runs no code. The plugin only tells Securo where Zapier's MCP server is (`mcp.zapier.com`) and that it takes your connection token; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. At [mcp.zapier.com](https://mcp.zapier.com), create a server, add the apps and actions you want the agents to have, then under **API token** click **Generate token** and copy it (it is shown only once). Zapier's free plan includes 100 tasks a month.
3. In Securo, open the Zapier server under MCP servers and paste the connection token. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

Your apps are connected on Zapier's side, with their own sign-in; the agents get only the actions you added to that server. Anyone with the token can run them, so treat it like a password; rotate it on Zapier if it leaks.

## Privacy

What an agent sends through this server goes to Zapier, under Zapier's own terms. Your Securo data stays on your server; the agent only sends what the task needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
