# salesforce-docs-mcp-server

An MCP server that lets an AI assistant search this catalog without opening the large `index.md` files. Read-only: it reads the files in this repo and calls nothing else.

It returns links to `developer.salesforce.com` pages, not the text of those pages.

## Tools

| Tool | Use |
|---|---|
| `sfdocs_search_pages` | Find pages by words in the title or URL path. Optional `area` and `section` filters, paging with `limit` and `offset`. Archived snapshots are skipped unless the area is named or `include_archived` is set. |
| `sfdocs_list_areas` | List the documentation areas with description and page count; archived snapshots are marked. Optional text filter. |
| `sfdocs_get_area` | Notes and section list of one area. |
| `sfdocs_get_view` | Read a curated view (`communications` for telco, `agent-script` for Agent Script), whole or one section. |

## Requirements

Node.js 20.3 or newer, and a clone of this repo.

## Build

```bash
cd mcp
npm install
npm run build
npm run smoke   # optional self-check: calls every tool over stdio and HTTP
```

## Run locally (Claude Desktop, Claude Code)

The assistant starts the server itself. Add this to the MCP settings of the app, with the path to your clone:

```json
{
  "mcpServers": {
    "salesforce-docs": {
      "command": "node",
      "args": ["/path/to/salesforce-docs/mcp/dist/index.js"]
    }
  }
}
```

Claude Code, one command:

```bash
claude mcp add salesforce-docs -- node /path/to/salesforce-docs/mcp/dist/index.js
```

On Windows use the full path with forward slashes or doubled backslashes, for example `C:/code/salesforce-docs/mcp/dist/index.js`.

## Run from the plugin

The Claude Code and Codex plugins start `bundle/server.mjs`, a single file that contains the server and its dependencies, so users do not install or build anything. After a change in `src/` or in the dependencies, run `npm run bundle` and commit the result. CI fails when the file is out of date.

## Run as an HTTP server

```bash
npm run start:http
# listens on http://127.0.0.1:3000/mcp
```

This works in every shell, including Windows. It is the same as `node dist/index.js --http`.

By default it answers only on this computer. To serve it from a host that other people reach:

```bash
# macOS, Linux, Git Bash
HOST=0.0.0.0 ALLOWED_HOSTS=mcp.example.com PORT=3000 npm run start:http
```

```powershell
# Windows PowerShell
$env:HOST="0.0.0.0"; $env:ALLOWED_HOSTS="mcp.example.com"; $env:PORT="3000"; npm run start:http
```

**No login is built in.** The catalog is the content of a public repo, so the server exposes nothing private, but anyone who can reach the address can use it. Put it behind your own access control (reverse proxy, VPN or an identity-aware gateway) before sharing the address. Hosting is not set up by this repo.

## Settings

| Variable | Default | Meaning |
|---|---|---|
| `SF_DOCS_ROOT` | the repo this folder is in | Folder of the catalog to serve |
| `TRANSPORT` | `stdio` | `http` to serve over HTTP (same as the `--http` argument) |
| `PORT` | `3000` | HTTP port |
| `HOST` | `127.0.0.1` | HTTP bind address |
| `ALLOWED_HOSTS` | none | Comma-separated public host names; required when `HOST` is not localhost |

## After a catalog refresh

The catalog is loaded when the server starts. Restart the server (or the assistant app) after `scripts/refresh_from_llms.py` or `git pull`.

## Evaluation

`evaluation.xml` holds 10 questions with known answers for checking that an assistant can use the tools. The answers are names, not counts, so they survive a normal refresh; re-check them if Salesforce renames an area or section.
