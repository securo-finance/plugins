# Resend email

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Resend MCP server, so they can send email: your monthly summary, a reminder before a bill is due, or a routine's report, straight to your inbox.

It runs no code. The plugin only tells Securo where Resend's MCP server is (`mcp.resend.com`) and that it takes your API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API key at [resend.com/api-keys](https://resend.com/api-keys) and set up a sender domain or address there. Resend's free plan includes 3,000 emails a month (100 a day).
3. In Securo, open the Resend server under MCP servers and paste the API key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent and ask it something.

The server has many tools, including ones that manage your Resend account (API keys, domains, contacts). Turn on only the email ones an agent needs, such as `send-email`.

## Privacy

What an agent sends through this server goes to Resend, under Resend's own terms. Your Securo data stays on your server; the agent only sends what the task needs. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
