/**
 * Self-check: starts the built server (stdio, then HTTP), calls every tool and exits non-zero on any failure.
 * Run with: npm run build && npm run smoke
 */
import { strict as assert } from "node:assert";
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { Client, StreamableHTTPClientTransport } from "@modelcontextprotocol/client";
import { getDefaultEnvironment, StdioClientTransport } from "@modelcontextprotocol/client/stdio";

type Result = { isError?: boolean; content: unknown; structuredContent?: unknown };
const textOf = (r: Result) => (r.content as { text: string }[]).map(c => c.text).join("\n");

async function check(client: Client, label: string): Promise<void> {
  const call = (name: string, args: Record<string, unknown> = {}) =>
    client.callTool({ name, arguments: args }) as Promise<Result>;

  const { tools } = await client.listTools();
  assert.deepEqual(tools.map(t => t.name).sort(), ["sfdocs_get_area", "sfdocs_get_view", "sfdocs_list_areas", "sfdocs_search_pages"]);
  for (const tool of tools) assert.equal(tool.annotations?.readOnlyHint, true, `${tool.name} must be read-only`);

  // Search: JSON, filters, pagination
  const search = await call("sfdocs_search_pages", { query: "TMF622", response_format: "json" });
  assert.ok(!search.isError, textOf(search));
  const page = search.structuredContent as { total: number; pages: { area: string; url: string }[] };
  assert.ok(page.total >= 5 && page.pages.every(p => p.area === "industries-integrations"), "TMF622 lives in industries-integrations");
  assert.ok(page.pages.every(p => p.url.startsWith("https://developer.salesforce.com/")));

  const first = await call("sfdocs_search_pages", { query: "order", area: "revenue-cloud", limit: 3, response_format: "json" });
  const p1 = first.structuredContent as { pages: { url: string }[]; has_more: boolean; next_offset: number; total: number };
  assert.equal(p1.pages.length, 3);
  assert.equal(p1.has_more, true);
  const second = await call("sfdocs_search_pages", { query: "order", area: "revenue-cloud", limit: 3, offset: p1.next_offset, response_format: "json" });
  const p2 = second.structuredContent as { pages: { url: string }[] };
  assert.ok(!p2.pages.some(a => p1.pages.some(b => a.url === b.url)), "pages must not repeat across offsets");

  const big = await call("sfdocs_search_pages", { query: "apex", limit: 100 });
  assert.ok(textOf(big).length <= 25_000, "response stays under the character limit");
  assert.match(textOf(big), /More results: call again with offset=\d+/);

  // Archived snapshots: skipped by default, searched when the area is named or include_archived is set
  const method = await call("sfdocs_search_pages", { query: "getExpression", area: "product-docs", section: "apexref" });
  assert.match(textOf(method), /apex_pages_action\.htm/);
  const current = await call("sfdocs_search_pages", { query: "getExpression", response_format: "json" });
  const withOld = await call("sfdocs_search_pages", { query: "getExpression", include_archived: true, response_format: "json" });
  const currentPages = (current.structuredContent as { pages: { area: string }[] }).pages;
  const allPages = (withOld.structuredContent as { total: number; pages: { area: string }[] });
  assert.ok(!currentPages.some(p => p.area === "product-docs"), "archived areas are skipped by default");
  assert.ok(allPages.total > currentPages.length && allPages.pages.some(p => p.area === "product-docs"));

  const none = await call("sfdocs_search_pages", { query: "zzzqqqxxx" });
  assert.ok(!none.isError && /No pages match/.test(textOf(none)));

  // Words that are only in the host name must not match every page; a blank query matches nothing
  const host = await call("sfdocs_search_pages", { query: "developer salesforce com", response_format: "json" });
  assert.ok((host.structuredContent as { total: number }).total < 2000, "host-name words must not match the whole catalog");
  const narrowed = await call("sfdocs_search_pages", { query: "TMF622 salesforce", response_format: "json" });
  assert.ok((narrowed.structuredContent as { total: number }).total < page.total, "a host-name word must still narrow the search");
  const blank = await call("sfdocs_search_pages", { query: "    " });
  assert.equal(blank.isError, true, "a blank query is rejected");

  // Errors the model can act on
  const short = await call("sfdocs_search_pages", { query: "a" });
  assert.equal(short.isError, true, "a one-character query is rejected");
  const badArea = await call("sfdocs_search_pages", { query: "order", area: "revenue" });
  assert.equal(badArea.isError, true);
  assert.match(textOf(badArea), /revenue-cloud/, "unknown area suggests the close name");
  const traversal = await call("sfdocs_get_area", { area: "../scripts" });
  assert.equal(traversal.isError, true, "paths are not accepted as area names");

  // Areas
  const areas = await call("sfdocs_list_areas", { response_format: "json" });
  const list = areas.structuredContent as { total: number; areas: { area: string; pages: number; description: string; archived: boolean }[] };
  assert.ok(list.total >= 50, "the catalog has more than 50 areas");
  assert.equal(list.areas.find(a => a.area === "product-docs")?.archived, true);
  assert.equal(list.areas.find(a => a.area === "revenue-cloud")?.archived, false);
  assert.ok(list.areas.every(a => a.description.length > 0 && a.pages > 0));
  const tmf = await call("sfdocs_list_areas", { query: "TM Forum" });
  assert.match(textOf(tmf), /industries-integrations/);

  const area = await call("sfdocs_get_area", { area: "revenue-cloud", response_format: "json" });
  const detail = area.structuredContent as { pages: number; sections: { name: string; pages: number }[] };
  assert.equal(detail.sections.reduce((n, s) => n + s.pages, 0), detail.pages);
  assert.ok(detail.sections.some(s => s.name === "Revenue Management Developer Guide"));

  // Views
  const views = await call("sfdocs_get_view");
  assert.match(textOf(views), /communications/);
  assert.match(textOf(views), /agent-script/);
  const view = await call("sfdocs_get_view", { name: "communications", section: "TM Forum" });
  assert.match(textOf(view), /TMF622 v5 Product Ordering/);
  assert.ok(!/## 5\./.test(textOf(view)), "only the requested section is returned");
  const whole = await call("sfdocs_get_view", { name: "communications" });
  assert.ok(textOf(whole).length <= 25_000);
  const badSection = await call("sfdocs_get_view", { name: "communications", section: "billing zzz" });
  assert.equal(badSection.isError, true);
  assert.match(textOf(badSection), /TM Forum Open APIs/, "lists the sections that exist");

  console.error(`${label}: all checks passed`);
}

// 1. stdio
const stdio = new Client({ name: "smoke-test", version: "1.0.0" });
await stdio.connect(new StdioClientTransport({ command: "node", args: ["dist/index.js"], env: getDefaultEnvironment() }));
await check(stdio, "stdio");
await stdio.close();

// 1b. A Windows-style checkout: the same catalog with CRLF line ends must load the same pages
const crlfRoot = mkdtempSync(join(tmpdir(), "sfdocs-crlf-"));
const repoRoot = resolve("..");
for (const entry of readdirSync(repoRoot, { withFileTypes: true })) {
  const copy = (from: string, to: string) => writeFileSync(to, readFileSync(from, "utf8").replace(/\r?\n/g, "\r\n"));
  if (entry.isFile() && entry.name.endsWith(".md")) copy(join(repoRoot, entry.name), join(crlfRoot, entry.name));
  if (!entry.isDirectory() || entry.name.startsWith(".") || entry.name === "mcp" || entry.name === "scripts") continue;
  mkdirSync(join(crlfRoot, entry.name));
  for (const file of readdirSync(join(repoRoot, entry.name))) {
    if (file.endsWith(".md")) copy(join(repoRoot, entry.name, file), join(crlfRoot, entry.name, file));
  }
}
const crlf = new Client({ name: "smoke-test", version: "1.0.0" });
await crlf.connect(
  new StdioClientTransport({ command: "node", args: ["dist/index.js"], env: { ...getDefaultEnvironment(), SF_DOCS_ROOT: crlfRoot } })
);
await check(crlf, "stdio with CRLF files");
await crlf.close();
rmSync(crlfRoot, { recursive: true, force: true });

// 2. Streamable HTTP, including two requests at the same time
const port = 3917;
// started with the --http argument (what "npm run start:http" does)
const child = spawn("node", ["dist/index.js", "--http"], { env: { ...process.env, TRANSPORT: "", PORT: String(port) }, stdio: ["ignore", "ignore", "pipe"] });
try {
  await new Promise<void>((ok, fail) => {
    child.stderr.on("data", (d: Buffer) => d.toString().includes("listening") && ok());
    child.on("exit", code => fail(new Error(`HTTP server exited with code ${code}`)));
    setTimeout(() => fail(new Error("HTTP server did not start in 10 s")), 10_000);
  });
  const http = new Client({ name: "smoke-test", version: "1.0.0" });
  await http.connect(new StreamableHTTPClientTransport(new URL(`http://127.0.0.1:${port}/mcp`)));
  await check(http, "http");
  const both = await Promise.all(
    ["TMF622", "place order", "pricing", "agent api"].map(query => http.callTool({ name: "sfdocs_search_pages", arguments: { query } }))
  );
  assert.ok(both.every(r => !r.isError), "parallel requests must all succeed");
  console.error("http: parallel requests passed");
  await http.close();
} finally {
  child.kill();
}
console.error("Smoke test passed");
