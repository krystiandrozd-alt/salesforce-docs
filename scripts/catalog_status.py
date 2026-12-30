"""Helpers shared by catalog maintenance and search."""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

LIST_NAME = "salesforce-platform-docs-content-list.md"
ARCHIVE_LINE = re.compile(r"^- \[([a-z0-9-]+)\]\(\1/\) — kept as an archived snapshot$", re.M)


def archive_counts(root: Path) -> Counter[str]:
    path = root / LIST_NAME
    if not path.exists():
        return Counter()
    return Counter(ARCHIVE_LINE.findall(path.read_text(encoding="utf-8")))
