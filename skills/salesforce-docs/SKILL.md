---
name: salesforce-docs
description: Find the official Salesforce developer documentation page for an API, object, Apex class, metadata type or feature, including Communications Cloud, TM Forum (TMF) APIs, Revenue Cloud and Agent Script. Use when someone asks where something is documented, needs an official Salesforce link, or wants a claim about Salesforce checked against the docs.
---

# Salesforce docs

This plugin holds a catalog of links to `developer.salesforce.com`. It has page titles and URLs, not page text.

## Steps

1. For a broad question on telco, Revenue Management or Agent Script, call `sfdocs_get_view` without arguments and open the view that fits.
2. For one API, object, class or feature, call `sfdocs_search_pages` with its exact name, for example `TMF622` or `place order`.
3. Too many results: add a word, or limit by `area`. `sfdocs_list_areas` gives the area names.
4. No results: use fewer or shorter words before saying that a page does not exist.
5. Open the page URL and read it before stating what the feature does.

If the `sfdocs_` tools are not available but you can run commands, use the search script. The plugin folder is two levels above the folder of this file: quote the script path (it can contain spaces). On Linux/macOS, run `python3 "<plugin folder>/scripts/find.py" TMF622`; on Windows PowerShell, run `python "<plugin folder>/scripts/find.py" TMF622` (or use `py -3` if that is your Python launcher).

## Answering

- Give the page title and URL first, then the summary.
- Mark what the page states and what you infer.
- A page title or URL does not prove that a feature works, is generally available, or is included in a licence or org. Say so when the question depends on it.
- If you could not open the page, say that you only have the link.
- Tables in a view are a dated snapshot. Give the date with the answer.
- Archived areas are historical. Use them only when asked about older documentation.
- Setup, permissions, editions and licences are documented in Salesforce Help. The search tool does not cover Help pages.
