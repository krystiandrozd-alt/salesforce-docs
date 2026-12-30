# Salesforce Developer Documentation — Content Catalog

A per-product content catalog built from Salesforce's aggregated [`llms.txt`](https://developer.salesforce.com/docs/llms.txt) index (the `llmstxt.org`-standard list of all 54 product-specific documentation sections under `developer.salesforce.com`).

Designed to be read by an AI assistant (Claude or otherwise) as grounding material: each finished product gets its own folder with an `index.md` (complete page-by-page link list, extracted programmatically from the live source) and a `content.md` (a short synthesis written independently from the source, with citations — not copied prose).

## Status: 54 of 54 products done

Every currently listed product-specific `llms-*.txt` section has its own folder here. See [`salesforce-platform-docs-content-list.md`](salesforce-platform-docs-content-list.md) for the full 54-row table with links — that file is the authoritative index.

> Note: `headless-experience-layer`, `headless-three-sixty`, `hosted-mcp-servers`, and `multi-framework` are also covered in much greater depth in the companion repo [headless-toolkit](https://github.com/krystiandrozd-alt/headless-toolkit) (restructured per-area with grounded content, launch-announcement blogs, and the AIforce/Claudeforce brand hierarchy). Treat `headless-toolkit` as the primary source for those four; the folders here are the lighter per-`llms.txt` link catalog, kept for completeness rather than duplicating that deeper work.

## Archived snapshots

`product-docs` and `headless-three-sixty` are no longer listed in the upstream aggregate as of 2026-12-30. Their earlier indexes and summaries remain available, but are not part of the current-area count. Absence from the aggregate does not mean every page was retired. For current Apex and platform metadata/object references, start with [platform-apex](platform-apex/) and [platform-obj-meta-tool](platform-obj-meta-tool/).

## Curated views

Hand-written entry pages that bring together several catalog areas for one job. Every link (catalog pages, files in this repo, sections on the page) is checked by [`scripts/check_views.py`](scripts/check_views.py).

| View | For |
|---|---|
| [Communications Cloud — Telco Entry Page](views/communications.md) | Telco engagements: managed-package vs core track, CME APIs, TM Forum API availability, Revenue Management, Agentforce/MCP |
| [Agent Script and Agentforce DX](views/agent-script.md) | Agent authoring, control flow, action contracts, metadata versions, testing and deployment references |
| [Revenue Management](views/revenue-management.md) | Revenue Management capabilities (catalog, pricing, configurator, transactions, orchestration, usage, billing) by kind of reference: objects, APIs, actions, metadata, Apex; plus the other Revenue Cloud guides |

## MCP server

[`mcp/`](mcp/README.md) holds a small read-only MCP server so an AI assistant can search the catalog through tools (`sfdocs_search_pages`, `sfdocs_list_areas`, `sfdocs_get_area`, `sfdocs_get_view`) instead of opening the index files. It runs locally from a clone or as an HTTP server.

## Use it as a plugin (Claude Code and Codex)

The repo is also a plugin with one skill and the read-only search server from [`mcp/`](mcp/). It needs Node.js 20.3 or newer and no build step.

Claude Code:

```
/plugin marketplace add krystiandrozd-alt/salesforce-docs
/plugin install salesforce-docs@salesforce-docs
```

Codex:

```bash
codex plugin marketplace add krystiandrozd-alt/salesforce-docs
codex plugin add salesforce-docs@salesforce-docs
```

| File | Used by |
|---|---|
| `skills/` | Both. Edit skills only here |
| `.claude-plugin/` | Claude Code |
| `.codex-plugin/`, `.agents/plugins/marketplace.json` | Codex |
| `mcp/bundle/server.mjs` | Both. Generated from `mcp/src`; run `npm run bundle` in `mcp/` after a change there |

The Claude manifest has no `version`, because a fixed version would keep users on an old catalog. The Codex manifest has one: raise it in `.codex-plugin/plugin.json` when you publish a catalog refresh.

### Test the installation before publishing

From a committed checkout (the tests install the files tracked at `HEAD`), with Python 3.12, Git, Node.js and the two host CLIs on PATH:

```bash
python3 scripts/test_plugin.py
python3 scripts/plugin_install_smoke.py --host both
```

PowerShell 7 (native Windows or Linux):

```powershell
./scripts/test-plugin-install.ps1 -HostName both
```

Use `-HostName claude` or `-HostName codex` (Python: `--host`) to test just one installed CLI. The CI matrix installs the host versions pinned in `.github/workflows/plugin-install.yml` and runs all four OS/host combinations. On Windows Claude Code needs its supported shell setup (Git Bash on standard runners).

The tests use disposable profiles and a local Git marketplace via a reserved test URL. They do not use your tokens or modify your real plugin configuration. They require a real install (not just validating JSON), verify the installed skill, its Python fallback, and a live stdio MCP handshake, call all four tools including TMF622, and test the refresh of both catalog and skill. The source, installation directories and working directory contain spaces. A pre-existing `TRANSPORT=http` must not override the plugin's stdio configuration. No npm build is needed for the plugin. The test refresh is synthetic and is never published.

### Refresh an installed plugin

Claude Code:

```bash
claude plugin marketplace update salesforce-docs
claude plugin update salesforce-docs@salesforce-docs
```

Codex:

```bash
codex plugin marketplace upgrade salesforce-docs
```

Restart the host (or reload plugins in Claude Code) after refresh to avoid using an old in-memory catalog. For final acceptance, in a real authenticated session:

- Claude Code: confirm `/salesforce-docs:salesforce-docs` is available and invoke it with a TMF622 question; confirm the MCP call in the transcript.
- Codex: select/invoke the installed `salesforce-docs` skill and ask for TMF622, then inspect the MCP tool call.

Both hosts must return an official Salesforce documentation link, including the TMF622 v5 Product Ordering page. Check the actual tool call rather than accepting an answer from model memory. The automated test verifies Codex skill discovery through app-server and Claude skill installation plus MCP health; it does not assert a live model's skill selection or answer. Catalog links alone do not prove availability or licensing.

## Format per product folder

- `index.md` — every page link from that product's `llms-{product}.txt`, extracted programmatically (not hand-copied) to make even the largest indexes tractable and accurate.
- `scripts/refresh_from_llms.py` (repo root) — regenerates the current indexes, content list and README counts from the upstream `llms.txt`; keeps hand-written prose and historical snapshots. Use `--source-dir` to replay a complete set of verified source files. Sources are validated before writes. [CHANGELOG.md](CHANGELOG.md) tracks URL additions and removals per area.
- `scripts/find.py` (repo root) — searches current indexes by title or URL path, ranks current non-legacy and close title matches first, and prints area, section, page title and URL. Search archived areas explicitly with `--area` or `--include-archived`. Use it instead of opening a large index.
- `scripts/check_catalog.py` (repo root) — checks descriptions and counts and requires each area to be listed exactly once as current or archived. Runs with `check_views.py` on every pull request (`.github/workflows/check.yml`).
- `content.md` — a short synthesis from the index file's own overview text, with a section breakdown and a link back to `index.md` for the full list. Citations given per claim; no large verbatim copying (copyright).

## The ten largest indexes (by `index.md` size, from the refresh script)

| Product | Links | `index.md` size |
|---|---|---|
| [platform-obj-meta-tool](platform-obj-meta-tool/) | 6,342 | 924 KB |
| [commerce-cloud](commerce-cloud/) | 6,973 | 916 KB |
| [platform-apex](platform-apex/) | 5,796 | 906 KB |
| [data-cloud](data-cloud/) | 4,413 | 628 KB |
| [industries](industries/) | 3,860 | 564 KB |
| [platform-field-ref](platform-field-ref/) | 2,712 | 444 KB |
| [platform](platform/) | 2,888 | 400 KB |
| [service-cloud](service-cloud/) | 2,588 | 373 KB |
| [marketing-cloud](marketing-cloud/) | 2,200 | 306 KB |
| [industries-fsc-ins](industries-fsc-ins/) | 1,764 | 285 KB |

These are the largest current indexes. Each is a full link list, not full page text.

## Source

All entries trace back to `developer.salesforce.com/docs/llms-*.txt` and the pages they link to. Captured starting 2026-10-24. Last refreshed 2026-12-30 with [`scripts/refresh_from_llms.py`](scripts/refresh_from_llms.py).
