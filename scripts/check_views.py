#!/usr/bin/env python3
"""Check the links in views/*.md.

Usage: python3 scripts/check_views.py
For every curated view it checks that:
- every developer.salesforce.com link exists in a current (non-archived) index.md;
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


def main() -> int:
    known: set[str] = set()
    archived = archive_counts(ROOT)
    for idx in ROOT.glob("*/index.md"):
        if idx.parent.name in archived:
            continue
        known.update(URL.findall(idx.read_text(encoding="utf-8")))
    failed = 0
    for view in sorted((ROOT / "views").glob("*.md")):
        text = view.read_text(encoding="utf-8")
        urls = sorted(set(URL.findall(text)))
        missing = [u for u in urls if u not in known]
        local = local_problems(view, text)
        print(f"{view.relative_to(ROOT)}: {len(urls)} links, {len(missing)} missing, "
              f"{len(local)} broken file or section links")
        for u in missing:
            print(f"  MISSING {u}")
        for problem in local:
            print(f"  {problem}")
        failed += len(missing) + len(local)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
