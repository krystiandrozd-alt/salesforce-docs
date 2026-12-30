#!/usr/bin/env python3
"""Find pages in the catalog without opening a whole index.md.

Usage:
  python3 scripts/find.py TERM [TERM ...] [--area SLUG] [--limit N] [--include-archived]

Every TERM must appear in the page title or URL path (case does not matter).
Archived snapshots are excluded by default; --area explicitly searches that area.
Results prioritize current, non-legacy pages and closer title matches.
Prints one line per match: area | section | page title | URL.

Examples:
  python3 scripts/find.py TMF622
  python3 scripts/find.py place order --area revenue-cloud
  python3 scripts/find.py Queueable --area platform-apex
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from catalog_status import archive_counts

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| (.+) \| (https://\S+) \|$")
COUNT = re.compile(r" \(\d+ pages\)$")


def search(terms: list[str], area: str | None = None, include_archived: bool = False):
    terms = [t.strip().lower() for t in terms]
    if not terms or any(not t for t in terms):
        raise SystemExit("search terms must not be blank")
    if area is not None and not re.fullmatch(r"[a-z0-9-]+", area):
        raise SystemExit("area must be a catalog slug")
    archived = archive_counts(ROOT)
    paths = [ROOT / area / "index.md"] if area else sorted(ROOT.glob("*/index.md"))
    if area is None and not include_archived:
        paths = [path for path in paths if path.parent.name not in archived]
    for path in paths:
        if not path.exists():
            raise SystemExit(f"no such area: {path.parent.name}")
        section = ""
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.startswith("## "):
                    section = COUNT.sub("", line[3:].strip())
                    continue
                m = ROW.match(line.rstrip("\n"))
                if m:
                    haystack = f"{m.group(1)} {urlsplit(m.group(2)).path}".lower()
                    if all(t in haystack for t in terms):
                        yield path.parent.name, section, m.group(1), m.group(2)


def ranked_search(terms: list[str], area: str | None = None, include_archived: bool = False):
    """Rank current, non-legacy matches by title relevance, with stable source-order ties."""
    query = " ".join(" ".join(terms).lower().split())
    words = [term.strip().lower() for term in terms]
    archived = archive_counts(ROOT)

    def key(hit):
        slug, _, title, url = hit
        normalized = " ".join(title.lower().split())
        legacy = bool(re.search(r"\blegacy\b", normalized + " " + urlsplit(url).path.lower()))
        return (slug in archived,
                legacy and not any("legacy" in term for term in words),
                normalized != query,
                query not in normalized,
                not all(term in normalized for term in words))

    return sorted(search(terms, area, include_archived), key=key)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("terms", nargs="+")
    ap.add_argument("--area", help="search one folder only, for example revenue-cloud")
    ap.add_argument("--limit", type=int, default=25, help="most lines to print (default 25, 0 = all)")
    ap.add_argument("--include-archived", action="store_true", help="also search historical snapshots")
    a = ap.parse_args()
    if a.limit < 0:
        ap.error("--limit must be zero or positive")
    archived = archive_counts(ROOT)
    if a.area in archived or a.include_archived:
        print("warning: archived results are historical; verify official pages before use", file=sys.stderr)
    total = 0
    for total, hit in enumerate(ranked_search(a.terms, a.area, a.include_archived), 1):
        if not a.limit or total <= a.limit:
            print(" | ".join(hit))
    if a.limit and total > a.limit:
        print(f"... {total - a.limit} more; add a term, use --area, or --limit 0", file=sys.stderr)
    if not total:
        print("no match", file=sys.stderr)
    return 0 if total else 1


if __name__ == "__main__":
    sys.exit(main())
