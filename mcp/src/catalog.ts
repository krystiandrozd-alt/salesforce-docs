/**
 * Loads the link catalog (the *\/index.md files of this repo) into memory once.
 * The catalog is small (about 58,000 rows), so every search is a plain scan.
 */
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export interface Page {
  area: string;
  section: string;
  title: string;
  url: string;
}

export interface Section {
  name: string;
  pages: number;
}

export interface Area {
  slug: string;
  title: string;
  description: string;
  pages: number;
  sections: Section[];
  /** True when the area is no longer listed by Salesforce and is kept only as a historical snapshot. */
  archived: boolean;
}

export interface View {
  name: string;
  title: string;
  text: string;
}

export interface Catalog {
  root: string;
  areas: Area[];
  pages: Page[];
  views: View[];
  refreshed: string;
}

const ROW = /^\| (.+) \| (https?:\/\/\S+) \|$/;
const SECTION = /^## (.*?)(?: \(\d+ pages\))?$/;
const LIST_ROW = /^\| \d+ \| [^|]+ \| ([^|]+) \| \[folder\]\(([a-z0-9-]+)\/\) \| (.*) \|$/;
const ARCHIVE_LINE = /^- \[([a-z0-9-]+)\]\(\1\/\) — kept as an archived snapshot$/;
const LIST_FILE = "salesforce-platform-docs-content-list.md";

/** Reads a text file with Unix line ends, so a Windows checkout (CRLF) parses the same way. */
function readText(path: string): string {
  return readFileSync(path, "utf8").replace(/\r\n?/g, "\n");
}

/** Repo root: SF_DOCS_ROOT, or two folders above this file (mcp/dist or mcp/src). */
export function findRoot(): string {
  const fromEnv = process.env.SF_DOCS_ROOT;
  const root = fromEnv ? resolve(fromEnv) : resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
  if (!existsSync(join(root, LIST_FILE))) {
    throw new Error(
      `Catalog not found in ${root} (no ${LIST_FILE}). ` +
        "Set SF_DOCS_ROOT to the folder of your salesforce-docs clone."
    );
  }
  return root;
}

export function loadCatalog(root: string): Catalog {
  const described = new Map<string, { title: string; description: string }>();
  // Areas marked "kept as an archived snapshot" in the content list (same rule as scripts/catalog_status.py)
  const archived = new Set<string>();
  for (const line of readText(join(root, LIST_FILE)).split("\n")) {
    const m = LIST_ROW.exec(line);
    const gone = ARCHIVE_LINE.exec(line);
    if (gone) archived.add(gone[1]);
    if (m) described.set(m[2], {
        title: m[1].trim(),
        // the page count is reported separately, so drop the "**1,870 links.**" note
        description: m[3].replace(/\s*\*\*[\d,]+ links\.\*\*/g, "").trim()
      });
  }

  const areas: Area[] = [];
  const pages: Page[] = [];
  let refreshed = "";
  for (const slug of readdirSync(root).sort()) {
    const indexPath = join(root, slug, "index.md");
    if (!/^[a-z0-9-]+$/.test(slug) || !existsSync(indexPath) || !statSync(indexPath).isFile()) continue;
    const sections: Section[] = [];
    let current: Section | undefined;
    let count = 0;
    for (const line of readText(indexPath).split("\n")) {
      if (line.startsWith("## ")) {
        current = { name: SECTION.exec(line)?.[1] ?? line.slice(3), pages: 0 };
        sections.push(current);
        continue;
      }
      const m = ROW.exec(line);
      if (!m) {
        if (!refreshed) refreshed = /Last refreshed (\d{4}-\d{2}-\d{2})/.exec(line)?.[1] ?? "";
        continue;
      }
      pages.push({ area: slug, section: current?.name ?? "", title: m[1].replaceAll("\\|", "|"), url: m[2] });
      if (current) current.pages += 1;
      count += 1;
    }
    const info = described.get(slug);
    areas.push({
      slug,
      title: info?.title ?? slug,
      description:
        info?.description ??
        (archived.has(slug) ? "Archived snapshot: no longer listed by Salesforce; kept for historical reference." : ""),
      archived: archived.has(slug),
      pages: count,
      sections
    });
  }

  const views: View[] = [];
  const viewsDir = join(root, "views");
  if (existsSync(viewsDir)) {
    for (const file of readdirSync(viewsDir).sort()) {
      if (!file.endsWith(".md")) continue;
      const text = readText(join(viewsDir, file));
      views.push({ name: file.slice(0, -3), title: /^# (.+)$/m.exec(text)?.[1] ?? file, text });
    }
  }
  return { root, areas, pages, views, refreshed };
}

/** The hand-written content.md of one area. The slug must come from the catalog, never from user input directly. */
export function readAreaNotes(catalog: Catalog, slug: string): string {
  const path = join(catalog.root, slug, "content.md");
  return existsSync(path) ? readText(path) : "";
}

export interface SearchOptions {
  query: string;
  area?: string;
  section?: string;
  /** Also search archived snapshots when no area is given. Naming an area always searches it. */
  includeArchived?: boolean;
}

/** The part of a page URL that differs between pages: everything after "https://developer.salesforce.com/docs/". */
function urlPath(url: string): string {
  return url.replace(/^https?:\/\/[^/]+\/(?:docs\/)?/, "").toLowerCase();
}

/**
 * Every word of the query must appear in the page title or in the URL path. Title matches come first.
 * The host name is not searched: it is the same on every page, so words such as "salesforce" or
 * "developer" would otherwise match the whole catalog. A query with no words matches nothing.
 * Archived snapshots are skipped unless the area is named or includeArchived is set; when they are
 * included without a named area, their pages come after the current ones.
 */
export function searchPages(catalog: Catalog, { query, area, section, includeArchived }: SearchOptions): Page[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (words.length === 0) return [];
  const wantedSection = section?.toLowerCase();
  const archivedAreas = new Set(catalog.areas.filter(a => a.archived).map(a => a.slug));
  const inTitle: Page[] = [];
  const inUrlOnly: Page[] = [];
  const old: Page[] = [];
  for (const page of catalog.pages) {
    if (area && page.area !== area) continue;
    const isOld = !area && archivedAreas.has(page.area);
    if (isOld && !includeArchived) continue;
    if (wantedSection && !page.section.toLowerCase().includes(wantedSection)) continue;
    const title = page.title.toLowerCase();
    const titleHit = words.every(word => title.includes(word));
    if (!titleHit) {
      const haystack = `${title} ${urlPath(page.url)}`;
      if (!words.every(word => haystack.includes(word))) continue;
    }
    (isOld ? old : titleHit ? inTitle : inUrlOnly).push(page);
  }
  return [...inTitle, ...inUrlOnly, ...old];
}
