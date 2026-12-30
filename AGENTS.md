# Salesforce docs catalog

This folder is a link catalog. It is not the Salesforce Docs service that SF Pi calls through `sf_docs`.

Do not read oversized indexes whole. Search for page titles or object names and then open individual official pages. Use `platform-apex` for current Apex links and `platform-obj-meta-tool` for Metadata API, Tooling API and Object Reference. The content list identifies historical snapshots; these are excluded from normal search.

For telco / Communications Cloud questions, open `views/communications.md` first; for setup, licences and permissions open `views/communications-help.md`, for recent changes `views/release-notes-winter-27.md`, for upcoming integration deadlines `views/deadlines-spring-27.md`, and for the real status of Dreamforce 2026 announcements `views/dreamforce-2026-status.md`. For Agent Script and Agentforce DX, open `views/agent-script.md` for current authoring, syntax, metadata version and testing references. For Revenue Management (pricing, configurator, quote and order, orchestration, usage, billing), open `views/revenue-management.md` for the reference landing page of each capability. A link catalog is not proof of syntax, feature gates, entitlements, deployment readiness or runtime behavior. Treat `listed` Help rows as navigation only and `search` rows as partial evidence; separate GA/Beta/roadmap from edition, commercial entitlement, provisioning, configuration, permissions and actual org behavior.

If the `salesforce-docs` MCP server is connected (tools named `sfdocs_...`, see `mcp/README.md`), use `sfdocs_search_pages` and skip the steps below.

If you can run commands, search the whole catalog in one step instead of opening an index: `python3 scripts/find.py TMF622` or `python3 scripts/find.py place order --area revenue-cloud`. Each result line is: area | section | page title | URL. Use `--include-archived` only for intentional historical research.

Without commands, find one page like this:

1. Start at `salesforce-platform-docs-content-list.md` and open that product's `content.md`.
2. Search that product's `index.md` for the page title or object name. Read the matching line only.
3. Open the `developer.salesforce.com` URL on that line for fields and behavior. The index line is not the field list.

`sf_docs` inside SF Pi is a separate login. It stays empty until `/login sf-docs` or `SF_DOCS_MCP_ENDPOINT` and `SF_DOCS_MCP_TOKEN` are set. This catalog does not fill that login.
