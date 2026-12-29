# Securo plugins

The index behind the plugin catalog in [Securo](https://github.com/securo-finance/securo).

A plugin is a public GitHub repository with a `securo-plugin.json` at its root. A data plugin brings categories, category groups and rules to a workspace. A plugin with code adds integrations with outside services, run by Securo in an isolated runner. A plugin can also bring an MCP server for the workspace's AI agents, with no code. Securo shows a preview of exactly what changes before anything is installed: for a plugin with code, the hosts it reaches and what it may read or change, each with your stated reason.

There's no review step: any repository with the `securo-plugin` topic, a release and a valid manifest is listed. Plugins aren't reviewed by the Securo team, so read the preview.

## Publish a plugin

1. Create a public repository and add `securo-plugin.json` at its root (start from [`examples/streaming`](examples/streaming)).
2. Add the `securo-plugin` topic to the repository.
3. Publish a GitHub release. The index pins your plugin to the commit of the latest release, never to a branch, so pushing to `main` changes nothing until you release.

### Releases for an older Securo

When a release needs a newer Securo (`min_securo_version`), instances that haven't upgraded keep getting an earlier release that runs on theirs. Besides your latest release (the one GitHub marks Latest), the index lists, from your last 30 releases, the newest release for each older `min_securo_version`, by version number, up to 5 releases in all. Securo offers each instance the newest of them it can run. Drafts and pre-releases are never listed.

So you can raise `min_securo_version` to use a new Securo feature without dropping people on older versions.

### Release notes

Describe what changed in each GitHub release. The plugin's page in Securo lists them in its Releases tab, and someone installing or updating can open what's new for them before confirming. The index copies the descriptions of your last 30 releases (up to 256 KB in all, dropping the oldest first). Write them in Markdown. Securo loads no images from them: a Markdown image is shown as a link, and raw HTML, such as an image pasted into the release, is left out.

## The manifest

```json
{
  "id": "your-name/streaming",
  "name": { "en": "Streaming", "pt-BR": "Streaming" },
  "description": "A Streaming category with rules for the common video and music services.",
  "version": "1.0.0",
  "repository": "https://github.com/your-name/streaming",
  "license": "MIT",
  "min_securo_version": "0.18.0",
  "contributes": {
    "category_groups": [],
    "categories": [{ "key": "streaming", "name": "Streaming", "group": "lifestyle", "icon": "tv" }],
    "rules": [
      {
        "key": "video-and-music",
        "name": "Streaming services",
        "conditions_op": "or",
        "conditions": [{ "field": "description", "op": "contains", "value": "NETFLIX" }],
        "actions": [{ "op": "set_category", "value": "streaming" }]
      }
    ]
  }
}
```

- `id` is `owner/repository` in lowercase and must match where the plugin lives, as must `repository`.
- `version` is `MAJOR.MINOR.PATCH`; bump it with every release.
- Any text can be a string or a map of locales with an `en` entry.
- `key` identifies an item across versions: keep it stable, since renaming a key replaces the item. A category's `group` and a rule's `set_category` name a key of this plugin or a built-in one (`food`, `groceries`, `transport`, `lifestyle`, ...).
- Rule conditions use `description`, `payee`, `notes`, `amount`, `type`, `date` or `status`; actions are `set_category`, `set_description`, `append_notes` and `ignore`.
- `workspaces` is optional: `["personal"]` or `["business"]` limits the plugin to that type of workspace, and leaving it out means both. The catalog shows the limit and offers Install only where the plugin fits. Themes apply to the person, so a theme plugin is for both.
- Plugins with code add `runtime`, `network` and `api_scopes` (below).

Securo validates the whole manifest again before installing, so the preview is the final word on whether it applies.

## Plugins that bring an MCP server

A plugin can give a workspace's AI agents an MCP server, with no code of its own: the manifest says where the server is and what to send it. Start from [`examples/mcp-server`](examples/mcp-server). It needs Securo 0.25 or later, with agents enabled.

```json
{
  "min_securo_version": "0.25.0",
  "network": [{ "host": "mcp.example.com", "purpose": "The service's MCP server" }],
  "contributes": {
    "mcp_servers": [
      {
        "key": "web-search",
        "name": "Web search",
        "url": "https://mcp.example.com/mcp",
        "headers": { "Authorization": "Bearer {{api_key}}" },
        "fields": [{ "key": "api_key", "label": "API key", "secret": true }]
      }
    ]
  }
}
```

- The server's host must be listed in `network`, over `https`. A `{{field}}` fills in what the person types (an API key) in the path, the query or a header, never the host.
- `fields` are text; a `secret` field is stored encrypted and never shown again. Prefer a header to a key in the address.
- Securo sets the protocol headers itself (`Content-Type`, `Accept`, `Mcp-Session-Id` and the like): don't declare them.
- Only the workspace owner installs it; the preview shows the server and its host. The server gets no Securo token, and only what the agent sends it.

## Plugins with code

Start from [`examples/hello-sync`](examples/hello-sync). On top of the fields above:

```json
{
  "runtime": { "entrypoint": "hello_sync.plugin:plugin", "lockfile": "requirements.txt" },
  "network": [{ "host": "api.example.com", "purpose": "Reads your payouts" }],
  "api_scopes": [{ "scope": "transactions:write", "purpose": "Adds your payouts as transactions" }],
  "contributes": {
    "integrations": [
      {
        "key": "account",
        "name": "Example",
        "auth": "credentials",
        "fields": [{ "key": "api_key", "label": "API key", "secret": true }],
        "sync_minutes": 60
      }
    ]
  }
}
```

- `runtime.entrypoint` is `module:attribute`. Securo calls `attribute.<method>(params, context)`: `sync` on the schedule, and `oauth_url` / `oauth_exchange` for integrations with `"auth": "oauth"`. The example's docstring describes `context` and what `sync` returns.
- `runtime.lockfile` is a requirements file with a hash for every package (`uv export --format requirements-txt`). Packages install as wheels only, for Python 3.14.
- `network` lists every host the code may reach. Anything else is refused, and so are private addresses. Without `network`, nothing leaves the server.
- `api_scopes` gives the code a token for Securo's API, limited to those scopes, for each connection. Leave it out if the plugin doesn't touch the workspace.
- Only the workspace owner can install a plugin with code. The index copies the source at the release commit; Securo installs only that copy, checked against its sha256.

## Test your plugin locally

You don't need to publish anything to try a plugin in your own Securo:

```bash
python3 build_index.py local path/to/your-plugin --out site
python3 -m http.server 8787 --bind 127.0.0.1 --directory site
```

Then start Securo with:

```bash
PLUGINS_ENABLED=true
PLUGINS_INDEX_URL=http://127.0.0.1:8787/v1/index.json
```

When Securo runs in Docker, use `http://host.docker.internal:8787/v1/index.json` instead. Rebuild the index after each change to the manifest; the catalog checks each copy against its sha256.

## The index format

`v1/index.json` has one entry per listed release (a plugin's latest first, then the earlier ones for an older Securo), each with its pinned commit, the sha256 of the copied manifest, README and, for plugins with code, source archive, its icon's copy if it has one (named by the icon's own sha256), the plugin's release notes (one file per plugin, with its sha256), and what the catalog shows (name, description, counts per kind, locales, stars, dates). Securo fetches the index only when someone opens the catalog, reads manifests, READMEs, release notes and icons only from the index's own host and refuses any copy whose sha256 doesn't match. No instance talks to GitHub, and nothing is counted: popularity is GitHub stars.

You can host a mirror or your own index anywhere that serves static files and point `PLUGINS_INDEX_URL` at it.

## Revoking a plugin

[`revoked.json`](revoked.json) is the one list kept by hand:

```json
[{ "id": "someone/plugin", "reason": "Recategorizes every transaction" }]
```

A revoked plugin can't be installed or updated; workspaces that have it can still remove it. To report a plugin, open an issue.

The maintainers can also leave a plugin out of the published index altogether. That list is kept as a repository secret (`HIDDEN_PLUGINS`, one plugin id or word per line), not in this repository.

## License

[AGPL-3.0](LICENSE)
