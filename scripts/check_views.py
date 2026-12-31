#!/usr/bin/env python3
"""Check the links in views/*.md.

Usage: python3 scripts/check_views.py
For every curated view it checks that:
- every developer.salesforce.com link exists in a current (non-archived) index.md;
- every help.salesforce.com link is an article listed in views/help-links.tsv
  (offline check: it does not open the live page);
- every relative link (for example ../industries/index.md) points to a file in this repo;
- every in-page link (#section) matches a heading on that page.
Exits 1 and lists the problems if any link fails.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from catalog_status import archive_counts

ROOT = Path(__file__).resolve().parent.parent
URL = re.compile(r"https://developer\.salesforce\.com/[^\s|)>\]]+")
HELP_URL = re.compile(r"https://help\.salesforce\.com/[^\s|)>\]]+")
HELP_ID = re.compile(r"[?&]id=([^&#]+)")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*$", re.M)


def anchor(heading: str) -> str:
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", heading).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def local_problems(view: Path, text: str) -> list[str]:
    anchors = {anchor(h) for h in HEADING.findall(text)}
    out = []
    for target in sorted(set(MD_LINK.findall(text))):
        if re.match(r"[a-z][a-z0-9+.-]*:", target):
            continue  # http(s), mailto: checked elsewhere or external
        path, _, frag = target.partition("#")
        if path:
            if not (view.parent / path).resolve().exists():
                out.append(f"BROKEN FILE LINK {target}")
        elif frag and frag.lower() not in anchors:
            out.append(f"BROKEN SECTION LINK {target}")
    return out


def help_articles(root: Path) -> set[str]:
    """Article IDs recorded in views/help-links.tsv (first column, after the header)."""
    registry = root / "views" / "help-links.tsv"
    if not registry.exists():
        return set()
    lines = registry.read_text(encoding="utf-8").splitlines()[1:]
    return {line.split("\t", 1)[0] for line in lines if line.strip()}


def unlisted_help_links(text: str, articles: set[str]) -> list[str]:
    out = []
    for url in sorted(set(HELP_URL.findall(text))):
        match = HELP_ID.search(url)
        if not match or match.group(1) not in articles:
            out.append(url)
    return out


def main() -> int:
    known: set[str] = set()
    archived = archive_counts(ROOT)
    for idx in ROOT.glob("*/index.md"):
        if idx.parent.name in archived:
            continue
        known.update(URL.findall(idx.read_text(encoding="utf-8")))
    articles = help_articles(ROOT)
    failed = 0
    for view in sorted((ROOT / "views").glob("*.md")):
        text = view.read_text(encoding="utf-8")
        urls = sorted(set(URL.findall(text)))
        help_urls = set(HELP_URL.findall(text))
        missing = [u for u in urls if u not in known] + unlisted_help_links(text, articles)
        local = local_problems(view, text)
        print(f"{view.relative_to(ROOT)}: {len(urls) + len(help_urls)} links, {len(missing)} missing, "
              f"{len(local)} broken file or section links")
        for u in missing:
            print(f"  MISSING {u}")
        for problem in local:
            print(f"  {problem}")
        failed += len(missing) + len(local)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
