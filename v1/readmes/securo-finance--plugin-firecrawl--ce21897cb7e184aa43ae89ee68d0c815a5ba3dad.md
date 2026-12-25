# Firecrawl web reader

A [Securo](https://github.com/securo-finance/securo) plugin that gives your AI agents the Firecrawl MCP server: they can search the web and read pages to compare prices, find cheaper plans for your subscriptions, or follow news about your investments.

It runs no code. The plugin only tells Securo where Firecrawl's MCP server is (`firecrawl.dev`) and that it takes your API key; Securo then lists the server under **Agents > AI providers > MCP servers**, and you switch its tools on for each agent in the agent's **Tools** tab. Tools include `firecrawl_search`, `firecrawl_scrape`, `firecrawl_map`.

## Setup

1. Install the plugin from the catalog in Securo (needs Securo 0.25 or later, with agents enabled). Only the workspace owner can install it.
2. Create an API key at [https://www.firecrawl.dev/app/api-keys](https://www.firecrawl.dev/app/api-keys). Firecrawl's free plan includes 1,000 credits a month.
3. In Securo, open the Firecrawl server under MCP servers and paste the key. It is stored encrypted and never shown again.
4. Turn on the tools you want for an agent, then ask it something like "search the web for a cheaper internet plan in my city".

## Privacy

What an agent searches for or reads through this server is sent to Firecrawl, under Firecrawl's own terms. The key and everything else in Securo stay on your server. Remove the plugin to remove the server.

## License

[AGPL-3.0](LICENSE)
