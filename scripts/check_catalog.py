#!/usr/bin/env python3
"""Check that the hand-kept files agree with the generated indexes.

Usage: python3 scripts/check_catalog.py
For every <area>/ folder it checks that:
- content.md has a description (not empty, not a "no overview" placeholder);
- every page count quoted in content.md equals the number of links in index.md;
- the area has exactly one active row or exactly one archive marker;
- an active row has a description and at most one accurate link-count note.
It also warns when an active row or its content.md does not name the largest section
(areas with two or more sections), a sign that the description is out of date.
Exits 1 and lists the problems if any check fails; warnings do not change the exit code.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from catalog_status import archive_counts, LIST_NAME

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| https?://|^\| .+ \| https://\S+ \|$")
PLACEHOLDER = re.compile(r"no (overview text|description provided)", re.I)
LIST_ROW = re.compile(r"^\| \d+ \| [^|]+ \| [^|]+ \| \[folder\]\(([a-z0-9-]+)/\) \| (.*) \|$")


# every wording of a total page count that the refresh script rewrites (same pattern there)
TOTALS = re.compile(r"\b(\d[\d,]*)(?=-(?:page|link)(?: link)? list\b| page links\b| pages across \d+ sections\b| unique concepts\b)")


SECTION = re.compile(r"^## (.+) \((\d+) pages\)$", re.M)


def largest_section(index_text: str) -> str:
    """Name of the largest section, or "" when the area has fewer than two sections."""
    sections = SECTION.findall(index_text)
    return max(sections, key=lambda s: int(s[1]))[0] if len(sections) > 1 else ""


def names_section(text: str, section: str) -> bool:
    """True if the text names the section, ignoring wording such as "Developer Guide"."""
    name = re.sub(r"\s*\([^)]*\)", "", section)
    name = re.sub(r"^Salesforce ", "", name)
    name = re.sub(r"( REST)?( API)?( Developer| Implementation| Reference)*( Guide)?$", "", name)
    return name.lower() in text.lower()


def main() -> int:
    problems: list[str] = []
    warnings: list[str] = []
    rows: dict[str, list[str]] = {}
    archived = archive_counts(ROOT)
    for line in (ROOT / LIST_NAME).read_text(encoding="utf-8").splitlines():
        m = LIST_ROW.match(line)
        if m:
            rows.setdefault(m.group(1), []).append(m.group(2))
    areas = sorted(p.parent.name for p in ROOT.glob("*/index.md"))
    for slug in areas:
        n = sum(1 for l in (ROOT / slug / "index.md").read_text(encoding="utf-8").splitlines() if ROW.match(l))
        cpath = ROOT / slug / "content.md"
        if not cpath.exists():
            problems.append(f"{slug}: content.md is missing")
        else:
            text = cpath.read_text(encoding="utf-8")
            body = text.split("Section breakdown:")[0]
            body = "\n".join(l for l in body.splitlines()[1:] if l.strip() and not l.startswith(
                ("Synthesis written independently", "Overview as published")))
            if len(body.strip()) < 40 or (PLACEHOLDER.search(body) and len(body.strip()) < 120):
                problems.append(f"{slug}: content.md has no description")
            quoted = re.findall(r"Last refreshed [\d-]+: ([\d,]+) pages", text) + TOTALS.findall(text)
            for q in quoted:
                if int(q.replace(",", "")) != n:
                    problems.append(f"{slug}: content.md says {q} pages, index.md has {n}")
        got = rows.get(slug, [])
        marks = archived[slug]
        if len(got) + marks != 1:
            problems.append(f"{slug}: expected one active row or archive marker; found {len(got)} active, {marks} archived")
            continue
        if marks:
            continue  # historical snapshots keep their own count and description
        desc = got[0]
        top = largest_section((ROOT / slug / "index.md").read_text(encoding="utf-8"))
        if top:
            if not names_section(desc, top):
                warnings.append(f"{slug}: content list row does not name the largest section: {top}")
            if cpath.exists() and not names_section(body, top):
                warnings.append(f"{slug}: content.md description does not name the largest section: {top}")
        prose = re.sub(r"\*\*[\d,]+ links[^*]*\*\*", "", desc).strip(" .,")
        if PLACEHOLDER.search(desc) or len(prose) < 20:
            problems.append(f"{slug}: content list row has no description")
        notes = re.findall(r"\*\*([\d,]+) links", desc)
        if len(notes) > 1:
            problems.append(f"{slug}: content list row has {len(notes)} link-count notes")
        for q in notes:
            if int(q.replace(",", "")) != n:
                problems.append(f"{slug}: content list says {q} links, index.md has {n}")
    for slug in sorted((set(rows) | set(archived)) - set(areas)):
        problems.append(f"{slug}: listed in the content list but has no index.md")
    print(f"{len(areas)} areas checked ({len(rows)} active, {len(archived)} archived), {len(problems)} problems, {len(warnings)} warnings")
    for p in problems:
        print(f"  {p}")
    for w in warnings:
        # "::warning::" makes GitHub Actions show the line on the pull request
        print(f"::warning::{w}" if os.environ.get("GITHUB_ACTIONS") else f"  warning: {w}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
