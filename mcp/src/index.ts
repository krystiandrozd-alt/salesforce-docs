#!/usr/bin/env node
/**
 * MCP server for the Salesforce developer documentation link catalog in this repo.
 * Read-only. Serves stdio by default, Streamable HTTP with --http or TRANSPORT=http.
 */
import { createMcpExpressApp } from "@modelcontextprotocol/express";
import { toNodeHandler } from "@modelcontextprotocol/node";
import { createMcpHandler, McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import * as z from "zod/v4";

import { findRoot, loadCatalog, readAreaNotes, searchPages, type Area, type Catalog, type Page } from "./catalog.js";

const SERVER_NAME = "salesforce-docs-mcp-server";
const CHARACTER_LIMIT = 25_000;

// Loaded once at start and shared by every server instance
let catalog: Catalog;
try {
  catalog = loadCatalog(findRoot());
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exit(1);
}
const areaBySlug = new Map(catalog.areas.map(area => [area.slug, area]));

enum ResponseFormat {
  MARKDOWN = "markdown",
  JSON = "json"
}

const formatField = z
  .enum(ResponseFormat)
  .default(ResponseFormat.MARKDOWN)
  .describe("'markdown' for readable text, 'json' for structured data");

const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

function text(value: string) {
  return { content: [{ type: "text" as const, text: value }] };
}

/** Area slug check with a message that tells the model how to recover. */
function requireArea(slug: string): Area {
  const area = areaBySlug.get(slug);
  if (area) return area;
  const close = catalog.areas.filter(a => a.slug.includes(slug) || slug.includes(a.slug)).map(a => a.slug);
  throw new Error(
    `Unknown area '${slug}'.` +
      (close.length ? ` Did you mean: ${close.slice(0, 5).join(", ")}?` : "") +
      " Call sfdocs_list_areas for the valid area names."
  );
}

function createServer(): McpServer {
  const server = new McpServer({ name: SERVER_NAME, version: "1.0.0" });

  server.registerTool(
    "sfdocs_search_pages",
    {
      title: "Search Salesforce developer doc pages",
      description: `Find pages of the official Salesforce developer documentation (developer.salesforce.com) by words in the page title or URL.

Returns a list of page titles with their URL, area and section. It returns links only, never the page text: open the URL to read the page.
Every word of the query must match. Matching ignores case. The host name (developer.salesforce.com) is not searched, so 'salesforce' matches only pages that have it in the title or path. Pages whose title matches are listed before pages where only the URL matches.
Archived snapshots (areas Salesforce no longer lists, marked in sfdocs_list_areas) are skipped unless 'area' names one or include_archived is true.
When more matches exist, the result gives next_offset; call again with that offset.

Examples:
  - "Which page documents TMF622?" -> query="TMF622"
  - "Place Order API in Revenue Cloud" -> query="place order", area="revenue-cloud"
  - "Apex class JsonGenerator" -> query="JsonGenerator", area="platform-apex"
Use sfdocs_list_areas first when you do not know which area to search, and sfdocs_get_view for telco (Communications Cloud) questions.`,
      inputSchema: z.strictObject({
        query: z
          .string()
          .trim()
          .min(2)
          .max(200)
          .describe("One or more words; all must appear in the page title or URL path, e.g. 'TMF622' or 'place order'"),
        area: z
          .string()
          .min(1)
          .max(60)
          .optional()
          .describe("Limit the search to one area, e.g. 'revenue-cloud'. Names come from sfdocs_list_areas"),
        section: z
          .string()
          .min(1)
          .max(120)
          .optional()
          .describe("Limit to sections whose name contains this text, e.g. 'TM Forum' or 'apexref'"),
        include_archived: z
          .boolean()
          .default(false)
          .describe("Also search archived snapshots (areas Salesforce no longer lists). Not needed when 'area' names one"),
        limit: z.number().int().min(1).max(100).default(20).describe("Maximum number of pages to return"),
        offset: z.number().int().min(0).default(0).describe("Number of matches to skip, for pagination"),
        response_format: formatField
      }),
      annotations: READ_ONLY
    },
    async ({ query, area, section, include_archived, limit, offset, response_format }) => {
      if (area) requireArea(area);
      const matches = searchPages(catalog, { query, area, section, includeArchived: include_archived });
      const total = matches.length;

      const render = (pages: Page[]) => {
        const nextOffset = offset + pages.length;
        const hasMore = total > nextOffset;
        const page = { total, count: pages.length, offset, pages, has_more: hasMore, ...(hasMore ? { next_offset: nextOffset } : {}) };
        if (response_format === ResponseFormat.JSON) return { page, text: JSON.stringify(page, null, 2) };
        const lines = [`# Pages matching '${query}'`, `Showing ${pages.length} of ${total} (from ${offset + 1}).`, ""];
        for (const p of pages) lines.push(`- [${p.title}](${p.url}) — ${p.area} / ${p.section}`);
        if (hasMore) lines.push("", `More results: call again with offset=${nextOffset}, or add a word or an area to narrow the search.`);
        return { page, text: lines.join("\n") };
      };

      let pages = matches.slice(offset, offset + limit);
      let result = render(pages);
      while (pages.length > 1 && result.text.length > CHARACTER_LIMIT) {
        pages = pages.slice(0, Math.ceil(pages.length / 2));
        result = render(pages);
      }

      if (response_format === ResponseFormat.JSON) {
        return { content: [{ type: "text", text: result.text }], structuredContent: result.page };
      }
      if (pages.length === 0) {
        const where = area ? ` in area '${area}'` : "";
        const hint = total > 0
          ? `There are only ${total} matches; use a smaller offset.`
          : "Try fewer or shorter words, drop the area or section filter, or call sfdocs_list_areas to pick an area.";
        return text(`No pages match '${query}'${where}. ${hint}`);
      }
      return text(result.text);
    }
  );

  server.registerTool(
    "sfdocs_list_areas",
    {
      title: "List documentation areas",
      description: `List the documentation areas of the catalog (one per Salesforce product family, e.g. revenue-cloud, industries, data-cloud) with a one-line description and the number of pages. Areas marked 'archived snapshot' are no longer listed by Salesforce and are kept for historical reference only.

Use it to choose the 'area' argument of sfdocs_search_pages. Give 'query' to keep only areas whose name, description or section names contain that text.

Examples:
  - "Where are the TM Forum APIs documented?" -> query="TM Forum"
  - "What areas exist?" -> no arguments`,
      inputSchema: z.strictObject({
        query: z.string().min(2).max(100).optional().describe("Keep only areas whose name, description or section names contain this text, e.g. 'billing'"),
        response_format: formatField
      }),
      annotations: READ_ONLY
    },
    async ({ query, response_format }) => {
      const wanted = query?.toLowerCase();
      const areas = catalog.areas
        .filter(a => !wanted || `${a.slug} ${a.title} ${a.description} ${a.sections.map(sec => sec.name).join(" ")}`.toLowerCase().includes(wanted))
        .map(a => ({ area: a.slug, title: a.title, description: a.description, pages: a.pages, sections: a.sections.length, archived: a.archived }));
      const data = { total: areas.length, last_refreshed: catalog.refreshed, areas };
      if (response_format === ResponseFormat.JSON) {
        return { content: [{ type: "text", text: JSON.stringify(data, null, 2) }], structuredContent: data };
      }
      if (areas.length === 0) return text(`No area matches '${query}'. Call sfdocs_list_areas without arguments to see all ${catalog.areas.length}.`);
      const lines = [`# Documentation areas (${areas.length})`, `Catalog last refreshed: ${catalog.refreshed || "unknown"}.`, ""];
      for (const a of areas) lines.push(`- **${a.area}**${a.archived ? " [archived snapshot]" : ""} (${a.pages.toLocaleString("en-US")} pages, ${a.sections} sections): ${a.description}`);
      return text(lines.join("\n"));
    }
  );

  server.registerTool(
    "sfdocs_get_area",
    {
      title: "Get one documentation area",
      description: `Get the summary of one documentation area: the hand-written notes on what it covers and the list of its sections with page counts.

Use it before searching a large area, to pick the 'section' argument of sfdocs_search_pages. It does not list the pages themselves.

Example: "What is inside revenue-cloud?" -> area="revenue-cloud"`,
      inputSchema: z.strictObject({
        area: z.string().min(1).max(60).describe("Area name from sfdocs_list_areas, e.g. 'revenue-cloud'"),
        response_format: formatField
      }),
      annotations: READ_ONLY
    },
    async ({ area, response_format }) => {
      const found = requireArea(area);
      const notes = readAreaNotes(catalog, found.slug);
      const data = { area: found.slug, title: found.title, description: found.description, archived: found.archived, pages: found.pages, sections: found.sections, notes };
      if (response_format === ResponseFormat.JSON) {
        return { content: [{ type: "text", text: JSON.stringify(data, null, 2) }], structuredContent: data };
      }
      return text(notes || `# ${found.title}\n\n${found.description}\n\n` + found.sections.map(s => `- ${s.name}: ${s.pages} pages`).join("\n"));
    }
  );

  server.registerTool(
    "sfdocs_get_view",
    {
      title: "Get a curated view",
      description: `Read a curated, hand-written entry page that brings together the key pages of several areas for one job. Call it with no arguments to list the views.

The 'communications' view is the starting point for telco / Communications Cloud questions, and 'agent-script' for Agent Script and Agentforce DX. The communications view covers: managed-package versus core platform track, CME APIs, TM Forum (TMF) Open API availability tables, Revenue Management, Agentforce and MCP.
The tables in a view are a dated snapshot; the view states the date it was verified.

Examples:
  - "Which views exist?" -> no arguments
  - "Which TMF APIs does Salesforce expose?" -> name="communications", section="TM Forum"`,
      inputSchema: z.strictObject({
        name: z.string().min(1).max(60).optional().describe("View name, e.g. 'communications'. Omit to list the views"),
        section: z.string().min(2).max(120).optional().describe("Return only the section whose heading contains this text, e.g. 'TM Forum'")
      }),
      annotations: READ_ONLY
    },
    async ({ name, section }) => {
      if (!name) {
        if (catalog.views.length === 0) return text("This catalog has no curated views.");
        return text(["# Curated views", "", ...catalog.views.map(v => `- **${v.name}**: ${v.title}`)].join("\n"));
      }
      const view = catalog.views.find(v => v.name === name.toLowerCase());
      if (!view) {
        throw new Error(`Unknown view '${name}'. Available views: ${catalog.views.map(v => v.name).join(", ") || "none"}.`);
      }
      if (!section) {
        if (view.text.length <= CHARACTER_LIMIT) return text(view.text);
        const headings = view.text.split("\n").filter(line => line.startsWith("## ")).map(line => `- ${line.slice(3)}`);
        return text(`The view '${view.name}' is too long to return whole. Call again with one of these sections:\n${headings.join("\n")}`);
      }
      // Split on level-2 headings and return the first section whose heading matches
      const parts = view.text.split(/\n(?=## )/);
      const wanted = section.toLowerCase();
      const part = parts.find(p => p.startsWith("## ") && p.split("\n", 1)[0].toLowerCase().includes(wanted));
      if (!part) {
        const headings = parts.filter(p => p.startsWith("## ")).map(p => `- ${p.split("\n", 1)[0].slice(3)}`);
        throw new Error(`The view '${view.name}' has no section matching '${section}'. Sections:\n${headings.join("\n")}`);
      }
      return text(part.replace(/\n---\s*$/, "").trimEnd());
    }
  );

  return server;
}

// ---- Transport selection ----

// HTTP is chosen with TRANSPORT=http or the --http argument. The argument works the same in every
// shell, including Windows cmd.exe, where "TRANSPORT=http node ..." is not valid.
if (process.env.TRANSPORT === "http" || process.argv.includes("--http")) {
  // An IPv6 address may be given in brackets ("[::1]"); Node binds to the bare address
  const host = (process.env.HOST ?? "127.0.0.1").replace(/^\[(.*)\]$/, "$1");
  const allowedHosts = (process.env.ALLOWED_HOSTS ?? "").split(",").map(h => h.trim()).filter(Boolean);
  const isLocal = ["127.0.0.1", "localhost", "::1"].includes(host);
  if (!isLocal && allowedHosts.length === 0) {
    console.error("HOST is not localhost: set ALLOWED_HOSTS to the public host names this server answers for, e.g. ALLOWED_HOSTS=mcp.example.com");
    process.exit(1);
  }
  const handler = createMcpHandler(createServer);
  const app = allowedHosts.length ? createMcpExpressApp({ host, allowedHosts }) : createMcpExpressApp();
  const nodeHandler = toNodeHandler(handler);
  app.all("/mcp", (req, res) => void nodeHandler(req, res, req.body));
  const port = Number(process.env.PORT ?? 3000);
  app.listen(port, host, () => {
    console.error(`${SERVER_NAME} listening on http://${host.includes(":") ? `[${host}]` : host}:${port}/mcp (${catalog.pages.length} pages in ${catalog.areas.length} areas)`);
  });
} else {
  serveStdio(createServer);
  console.error(`${SERVER_NAME} running on stdio (${catalog.pages.length} pages in ${catalog.areas.length} areas)`);
}
