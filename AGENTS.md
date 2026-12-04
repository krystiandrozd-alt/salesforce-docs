# Salesforce docs catalog

This folder is a link catalog. It is not the Salesforce Docs service that SF Pi calls through `sf_docs`.

SF Pi does not see a page by reading an index whole. `product-docs/index.md` is about 1.87 MB and 12,977 links (6,533 unique pages). Loading it returns a file that is too large to use, so the page looks missing. It has one section per guide (`apexref`, `object_reference`, `api_meta` and five more); search inside the right section.

For telco / Communications Cloud questions, open `views/communications.md` first. It lists the key pages and the TMF API availability tables.

If the `salesforce-docs` MCP server is connected (tools named `sfdocs_...`, see `mcp/README.md`), use `sfdocs_search_pages` and skip the steps below.

If you can run commands, search the whole catalog in one step instead of opening an index: `python3 scripts/find.py TMF622` or `python3 scripts/find.py place order --area revenue-cloud`. Each result line is: area | section | page title | URL.

Without commands, find one page like this:

1. Start at `salesforce-platform-docs-content-list.md` and open that product's `content.md`.
2. Search that product's `index.md` for the page title or object name. Read the matching line only.
3. Open the `developer.salesforce.com` URL on that line for fields and behavior. The index line is not the field list.

`sf_docs` inside SF Pi is a separate login. It stays empty until `/login sf-docs` or `SF_DOCS_MCP_ENDPOINT` and `SF_DOCS_MCP_TOKEN` are set. This catalog does not fill that login.
