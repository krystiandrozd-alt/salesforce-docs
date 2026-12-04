#!/usr/bin/env python3
"""Find pages in the catalog without opening a whole index.md.

Usage:
  python3 scripts/find.py TERM [TERM ...] [--area SLUG] [--limit N]

Every TERM must appear in the page title or in the URL path (case does not matter).
The host name (developer.salesforce.com) is not searched.
Prints one line per match: area | section | page title | URL.

Examples:
  python3 scripts/find.py TMF622
  python3 scripts/find.py place order --area revenue-cloud
  python3 scripts/find.py getExpression --area product-docs
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| (.+) \| (https://\S+) \|$")
COUNT = re.compile(r" \(\d+ pages\)$")


HOST = re.compile(r"^https?://[^/]+/(?:docs/)?")


def haystack(title: str, url: str) -> str:
    """Title plus the URL path. The host is the same on every page, so it is not searched."""
    return f"{title} {HOST.sub('', url)}".lower()


def search(terms: list[str], area: str | None = None):
    terms = [t.lower() for t in terms]
    paths = [ROOT / area / "index.md"] if area else sorted(ROOT.glob("*/index.md"))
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
                if m and all(t in haystack(m.group(1), m.group(2)) for t in terms):
                    yield path.parent.name, section, m.group(1), m.group(2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("terms", nargs="+")
    ap.add_argument("--area", help="search one folder only, for example revenue-cloud")
    ap.add_argument("--limit", type=int, default=25, help="most lines to print (default 25, 0 = all)")
    a = ap.parse_args()
    total = 0
    for total, hit in enumerate(search(a.terms, a.area), 1):
        if not a.limit or total <= a.limit:
            print(" | ".join(hit))
    if a.limit and total > a.limit:
        print(f"... {total - a.limit} more; add a term, use --area, or --limit 0", file=sys.stderr)
    if not total:
        print("no match", file=sys.stderr)
    return 0 if total else 1


if __name__ == "__main__":
    sys.exit(main())
