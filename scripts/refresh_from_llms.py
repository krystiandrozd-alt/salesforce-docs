#!/usr/bin/env python3
"""Refresh this catalog from the official Salesforce llms.txt files.

Usage (live mode needs Playwright + Chromium):
  pip install playwright && python -m playwright install chromium
  python3 scripts/refresh_from_llms.py [--date YYYY-MM-DD]
  python3 scripts/refresh_from_llms.py --source-dir /path/to/verified-downloads [--date YYYY-MM-DD]

The source directory must contain llms.txt and every listed llms-<area>.txt.
All source files are parsed and validated before the first write.

What it does:
- reads https://developer.salesforce.com/docs/llms.txt and every llms-<area>.txt it lists;
- regenerates <area>/index.md (full link list, grouped by section) for every area;
- creates <area>/content.md for new areas; for existing areas it keeps the
  hand-written synthesis and only rewrites the "Section breakdown" block and the
  "Last refreshed" line;
- regenerates salesforce-platform-docs-content-list.md (keeps existing row
  descriptions, derives new rows from official titles and section names) and the status,
  count and top-ten parts of README.md;
- reports areas that disappeared from llms.txt (folders are left untouched);
- adds a dated entry to CHANGELOG.md listing the pages added and removed per area.
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from catalog_status import archive_counts

ROOT = Path(__file__).resolve().parent.parent
LLMS = "https://developer.salesforce.com/docs/llms.txt"
LINK = re.compile(r"^\s*- \[(.+?)\]\((https?://[^)\s]+)\)(?::\s*(.*))?$")
LIST_FILE = ROOT / "salesforce-platform-docs-content-list.md"


AREA_URL = re.compile(r"https://developer\.salesforce\.com/docs/llms-([a-z0-9-]+)\.txt")
DOC_URL = re.compile(r"https://developer\.salesforce\.com/[^\s|<>]+")


def read_areas(text: str) -> list[tuple[str, str, str]]:
    """Accept only the expected Salesforce area index URLs."""
    areas = []
    seen = set()
    for line in text.splitlines():
        m = LINK.match(line)
        if not m:
            if "/docs/llms-" in line and line.lstrip().startswith("- ["):
                raise ValueError(f"Malformed area entry: {line[:160]}")
            continue
        if "/docs/llms-" not in m.group(2):
            continue
        match = AREA_URL.fullmatch(m.group(2))
        if not match:
            raise ValueError(f"Unexpected area URL: {m.group(2)}")
        slug = match.group(1)
        if slug in seen:
            raise ValueError(f"Duplicate area: {slug}")
        seen.add(slug)
        areas.append((slug, m.group(1).strip(), clean(m.group(3) or "")))
    if not areas:
        raise ValueError("No product areas found in llms.txt; catalog unchanged")
    return areas


def fetch_all(source_dir: Path | None = None) -> tuple[list[tuple[str, str, str]], dict[str, str]]:
    if source_dir is not None:
        areas = read_areas((source_dir / "llms.txt").read_text(encoding="utf-8"))
        return areas, {slug: (source_dir / f"llms-{slug}.txt").read_text(encoding="utf-8")
                       for slug, _, _ in areas}

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        try:
            page = b.new_page()

            def get(url: str) -> str:
                r = page.goto(url, wait_until="domcontentloaded", timeout=120000)
                if not r or r.status != 200 or page.url != url:
                    raise RuntimeError(f"{url}: unexpected response ({r.status if r else '?'}, {page.url})")
                return page.evaluate("document.body.innerText")

            areas = read_areas(get(LLMS))
            texts = {}
            for slug, _, _ in areas:
                print(f"fetch {slug}", file=sys.stderr)
                texts[slug] = get(f"https://developer.salesforce.com/docs/llms-{slug}.txt")
            return areas, texts
        finally:
            b.close()


PLACEHOLDER = re.compile(r"write a brief description of the repository", re.I)


def clean(desc: str) -> str:
    """Drop Salesforce's unfilled template description."""
    return "" if PLACEHOLDER.search(desc or "") else (desc or "").strip()


def parse(text: str) -> tuple[str, list[tuple[str, list[tuple[str, str]]]]]:
    overview, sections, cur, in_overview = [], [], None, False
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            in_overview = name.lower() == "overview"
            cur = None if in_overview else (name, [])
            if cur:
                sections.append(cur)
            continue
        m = LINK.match(line)
        if m and cur is not None:
            cur[1].append((m.group(1).replace("|", "\\|").strip(), m.group(2)))
        elif in_overview and line.strip() and not line.startswith("#"):
            overview.append(line.strip())
    sections = [s for s in sections if s[1]]
    return clean(" ".join(overview)), split_by_guide(sections)


def validate_sources(areas, texts):
    """Fail closed on empty, malformed or partially parsed source documents."""
    parsed = {}
    for slug, _, _ in areas:
        text = texts[slug]
        overview, sections = parse(text)
        links = [u for _, rows in sections for _, u in rows]
        candidates = [line for line in text.splitlines() if line.lstrip().startswith("- [")]
        expected = [m.group(2) for line in candidates if (m := LINK.match(line))]
        if len(expected) != len(candidates):
            raise ValueError(f"{slug}: malformed documentation link")
        if not links or len(links) != len(expected):
            raise ValueError(f"{slug}: empty or partially parsed source ({len(links)}/{len(expected)} links)")
        if any(not DOC_URL.fullmatch(u) for u in links):
            raise ValueError(f"{slug}: unexpected documentation URL")
        parsed[slug] = overview, sections
    return parsed


GUIDE = re.compile(r"/docs/atlas\.[a-z-]+\.([a-z0-9_]+)\.meta/")


def split_by_guide(sections):
    """Split a section that mixes several guides into one section per guide.

    llms-product-docs.txt lists every page of several guides under one "Pages"
    heading. The guide id is in the URL (atlas.en-us.<guide>.meta). No row is
    dropped or merged; rows keep their source order inside each guide.
    """
    out = []
    for name, links in sections:
        groups: dict[str, list[tuple[str, str]]] = {}
        for t, u in links:
            m = GUIDE.search(u)
            groups.setdefault(m.group(1) if m else "", []).append((t, u))
        if len(groups) < 2:
            out.append((name, links))
            continue
        for gid, rows in groups.items():
            label = f"{name}: {gid} (first page: {rows[0][0]})" if gid else f"{name}: other"
            out.append((label, rows))
    return out


def write_index(slug: str, title: str, sections, today: str) -> int:
    n = sum(len(s[1]) for s in sections)
    out = [
        f"# {title} -- Index",
        "",
        f"Source: [llms-{slug}.txt](https://developer.salesforce.com/docs/llms-{slug}.txt).",
        "",
        f"Full link list extracted programmatically from the live source file ({n} page links across "
        f"{len(sections)} sections). Last refreshed {today} by `scripts/refresh_from_llms.py`.",
        "",
    ]
    for name, links in sections:
        out += [f"## {name} ({len(links)} pages)", "", "| Page | URL |", "|---|---|"]
        out += [f"| {t} | {u} |" for t, u in links]
        out.append("")
    (ROOT / slug).mkdir(exist_ok=True)
    (ROOT / slug / "index.md").write_text("\n".join(out), encoding="utf-8")
    return n


def breakdown(sections) -> str:
    return "Section breakdown:\n" + "\n".join(f"- **{n}** — {len(l)} pages" for n, l in sections) + "\n"


# a total page count quoted in hand-written prose; the number is kept in step with the index
TOTALS = re.compile(r"\b(\d[\d,]*)(?=-(?:page|link)(?: link)? list\b| page links\b| pages across \d+ sections\b| unique concepts\b)")


def write_content(slug: str, title: str, overview: str, sections, today: str, n: int) -> bool:
    path = ROOT / slug / "content.md"
    stamp = f"*Last refreshed {today}: {n} pages in {len(sections)} sections (counts from the live source).*"
    if not path.exists():
        body = [
            f"# {title} — Content",
            "",
            "Overview derived from the source section titles (not page text).",
            "",
            section_summary(title, sections),
            "",
            breakdown(sections),
            f"*Source: [`llms-{slug}.txt`](https://developer.salesforce.com/docs/llms-{slug}.txt) — official aggregated index.*",
            "",
            stamp,
            "",
            "## Extraction notes",
            "",
            f"Built programmatically from the section listing; no deep page-by-page review. See [index.md](index.md) for the full {n}-page link list.",
            "",
        ]
        path.write_text("\n".join(body), encoding="utf-8")
        return True
    text = path.read_text(encoding="utf-8")
    new_bd = breakdown(sections)
    if re.search(r"Section breakdown:\n(?:- .*\n?)+", text):
        text = re.sub(r"Section breakdown:\n(?:- .*\n?)+", new_bd, text, count=1)
    # remove the old stamp together with the blank lines around it, so repeated
    # refreshes do not add one more blank line each time
    text = re.sub(r"\n+\*Last refreshed [^\n]*\*\n+", "\n\n", text)
    # keep the page count in the hand-written "Extraction notes" in step with the index
    # (any wording of the total: "full N-page link list", "N-link list", "N page links", ...)
    text = TOTALS.sub(lambda m: f"{n:,}" if "," in m.group(1) else str(n), text)
    text = re.sub(r"\n+## Extraction notes", "\n\n" + stamp + "\n\n## Extraction notes", text, count=1) if "## Extraction notes" in text \
        else text.rstrip() + "\n\n" + stamp + "\n"
    path.write_text(text, encoding="utf-8")
    return False


def section_summary(title: str, sections) -> str:
    names = "; ".join(name for name, _ in sections)
    return f"{title} documentation link catalog. Sections in the source: {names}. See index.md for page titles and URLs."


def old_descriptions() -> dict[str, str]:
    d = {}
    if LIST_FILE.exists():
        for line in LIST_FILE.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\| \d+ \| [^|]+ \| [^|]+ \| \[folder\]\(([a-z0-9-]+)/\) \| (.*) \|$", line)
            if m:
                d[m.group(1)] = m.group(2)
    return d


CHANGELOG = ROOT / "CHANGELOG.md"
ROW = re.compile(r"^\| (.+) \| (https?://\S+) \|$")
MAX_LISTED = 40


def index_pages(slug: str) -> dict[str, str]:
    """URL -> title for the index.md currently on disk (empty if the area is new)."""
    path = ROOT / slug / "index.md"
    if not path.exists():
        return {}
    pages = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            pages.setdefault(m.group(2), m.group(1))
    return pages


def changelog_entry(today: str, changes: dict[str, tuple[dict[str, str], dict[str, str]]], gone: list[str]) -> str:
    """One dated entry: pages added and removed per area since the previous refresh."""
    added = sum(len(a) for a, _ in changes.values())
    removed = sum(len(r) for _, r in changes.values())
    out = [f"## {today}", "", f"{added:,} URL additions, {removed:,} URL removals, across {len(changes)} current areas (counted per area)."]
    if gone:
        out.append(f"Areas no longer listed in llms.txt: {', '.join(gone)}.")
    out.append("")
    for slug in sorted(changes):
        add, rem = changes[slug]
        out += [f"### {slug} (+{len(add)} / -{len(rem)})", ""]
        for sign, pages in (("+", add), ("-", rem)):
            items = sorted(pages.items(), key=lambda kv: kv[1].lower())
            out += [f"- {sign} [{t}]({u})" for u, t in items[:MAX_LISTED]]
            if len(items) > MAX_LISTED:
                out.append(f"- {sign} ... and {len(items) - MAX_LISTED} more")
        out.append("")
    return "\n".join(out)


def write_changelog(entry: str) -> None:
    head = ("# Changelog\n\nURL additions/removals counted within each current area at each refresh (moves between areas can appear on both sides; no longer listed areas remain archived). "
            "Written by `scripts/refresh_from_llms.py`; newest first. "
            "A removed page that a curated view links to is reported by `scripts/check_views.py`.\n\n")
    old = CHANGELOG.read_text(encoding="utf-8") if CHANGELOG.exists() else head
    if not old.startswith("# Changelog"):
        old = head + old
    top, sep, rest = old.partition("\n## ")
    CHANGELOG.write_text(top.rstrip("\n") + "\n\n" + entry.rstrip("\n") + "\n" + (sep + rest if sep else ""), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", type=lambda value: date.fromisoformat(value).isoformat(), default=date.today().isoformat())
    ap.add_argument("--source-dir", type=Path, help="directory with the complete captured upstream llms.txt set")
    ap.add_argument("--allow-large-area-removal", action="store_true",
                    help="allow removal of more than 20 percent of previously active areas after manual review")
    a = ap.parse_args()
    today = a.date
    descs = old_descriptions()
    areas, texts = fetch_all(a.source_dir)
    parsed = validate_sources(areas, texts)
    missing = set(descs) - {slug for slug, _, _ in areas}
    if descs and len(missing) > len(descs) / 5 and not a.allow_large_area_removal:
        raise ValueError(f"{len(missing)} of {len(descs)} previous active areas disappeared; "
                         "verify the aggregate source before using --allow-large-area-removal")
    previous_archive = set(archive_counts(ROOT))
    rows, sizes, created = [], [], []
    changes: dict[str, tuple[dict[str, str], dict[str, str]]] = {}
    for i, (slug, title, desc) in enumerate(areas, 1):
        overview, sections = parsed[slug]
        before = index_pages(slug)
        n = write_index(slug, title, sections, today)
        after = index_pages(slug)
        add = {u: t for u, t in after.items() if u not in before}
        rem = {u: t for u, t in before.items() if u not in after}
        if add or rem:
            changes[slug] = (add, rem)
        if write_content(slug, title, overview, sections, today, n):
            created.append(slug)
        d = clean(descs.get(slug, "")) or section_summary(title, sections)
        # drop every older link-count note ("**6,844 links — 2nd largest.**", "**2,872 links across 25 sections.**")
        d = re.sub(r"\s*\*\*[\d,]+ links[^*]*\.\*\*", "", d).strip()
        # a hand-written count inside the sentence ("**12,977 links** (6,533 unique pages)") is
        # updated in place; only add the note at the end when the row has none
        d, kept = re.subn(r"\*\*[\d,]+ links\*\*", f"**{n:,} links**", d)
        if n >= 1000 and not kept:
            d += f" **{n:,} links.**"
        rows.append(f"| {i} | ✅ | {title} | [folder]({slug}/) | {d} |")
        sizes.append((slug, n, (ROOT / slug / "index.md").stat().st_size))
    gone = sorted(p.name for p in ROOT.iterdir() if p.is_dir() and (p / "index.md").exists()
                  and p.name not in {s for s, _, _ in areas})
    total = len(areas)
    lst = [
        "# Salesforce Developer Documentation — Content List (Index)",
        "",
        f"Source: [`{LLMS}`]({LLMS}) (aggregated index, llmstxt.org standard)",
        f"Captured: 2026-10-24. Last refreshed: {today} with `scripts/refresh_from_llms.py` (all currently listed areas regenerated from the upstream source).",
        "",
        f"This is the authoritative index of all {total} product-specific `llms.txt` sections published under the Developer Documentation Portal. "
        "Each product has its own folder (`index.md` + `content.md`, full link list + synthesis) — see [README.md](README.md) for the folder format.",
        "",
        f"**{total} of {total} done.**",
        "",
        "| # | Status | Product | Folder | Description |",
        "|---|---|---------|---------------|--------------|",
        *rows,
        "",
    ]
    if gone:
        lst += ["## No longer listed in llms.txt", "",
                "These snapshots are retained for historical reference; absence from the aggregate does not establish that individual documentation pages are retired. Verify links against official documentation before use.", "",
                *[f"- [{g}]({g}/) — kept as an archived snapshot" for g in gone], ""]
    LIST_FILE.write_text("\n".join(lst), encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = re.sub(r"all \d+ product-specific", f"all {total} product-specific", readme)
    readme = re.sub(r"## Status: \d+ of \d+ products done", f"## Status: {total} of {total} products done", readme)
    readme = re.sub(r"full \d+-row table", f"full {total}-row table", readme)
    top = sorted(sizes, key=lambda s: -s[2])[:10]
    table = "| Product | Links | `index.md` size |\n|---|---|---|\n" + "\n".join(
        f"| [{s}]({s}/) | {n:,} | {sz / 1048576:.2f} MB |" if sz >= 1048576 else f"| [{s}]({s}/) | {n:,} | {sz // 1024} KB |"
        for s, n, sz in top) + "\n"
    readme = re.sub(r"## The ten largest indexes \([^)]*\)\n\n(?:\|.*\n)+", "## The ten largest indexes (by `index.md` size, from the refresh script)\n\n" + table, readme)
    readme = re.sub(r"even `product-docs`, which alone is larger than the previous \d+ folders combined\.",
                    "including `product-docs`, the largest single index.", readme)
    if "scripts/refresh_from_llms.py" not in readme.split("## Format per product folder")[1].split("##")[0]:
        readme = readme.replace(
            "- `content.md` —",
            "- `scripts/refresh_from_llms.py` (repo root) — regenerates every `index.md`, the content list and README counts from the live `llms.txt`; keeps hand-written `content.md` prose.\n- `content.md` —", 1)
    readme = re.sub(r"Captured starting 2026-10-24\.[^\n]*", f"Captured starting 2026-10-24. Last refreshed {today} with [`scripts/refresh_from_llms.py`](scripts/refresh_from_llms.py).", readme)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    newly_gone = sorted(set(gone) - previous_archive)
    if changes or newly_gone:
        write_changelog(changelog_entry(today, changes, newly_gone))
    print(f"changelog: {sum(len(a) for a, _ in changes.values()):,} added, "
          f"{sum(len(r) for _, r in changes.values()):,} removed (see CHANGELOG.md)")
    print(f"areas: {total}; new folders: {', '.join(created) or 'none'}; no longer listed: {', '.join(gone) or 'none'}")
    print(f"pages: {sum(s[1] for s in sizes):,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
