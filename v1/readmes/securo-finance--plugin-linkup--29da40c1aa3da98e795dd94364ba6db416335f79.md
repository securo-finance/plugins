# Linkup web search

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Linkup MCP server: they can search the web and read pages to compare prices, find cheaper plans for your subscriptions, or follow news about your investments.

It runs no code. The plugin only tells Securo where Linkup's MCP server is (`linkup.so`) and that it takes your API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `linkup-search`, `linkup-fetch`, `linkup-research`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API key at [https://app.linkup.so](https://app.linkup.so). Linkup offers a free plan to start with.
3. In Securo, open the Linkup server under MCP servers and paste the key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent, then ask it something like "search the web for a cheaper internet plan in my city".

## Privacy

What an agent searches for or reads through this server is sent to Linkup, under Linkup's own terms. The key and everything else in Securo stay on your server. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
