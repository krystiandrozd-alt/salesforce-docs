"""Offline regression tests for catalog generation and historical snapshots."""
from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_catalog
import check_views
import find
import refresh_from_llms as refresh
from catalog_status import archive_counts, LIST_NAME

HOST = "https://developer.salesforce.com"
PAGE = f"{HOST}/docs/platform/example.md"
OLD_PAGE = f"{HOST}/docs/platform/historical.md"


def area(slug: str) -> str:
    return f"- [{slug}](https://developer.salesforce.com/docs/llms-{slug}.txt)\n"


def index(title: str, url: str) -> str:
    return f"# {title} -- Index\n\n## Guide (1 pages)\n\n| Page | URL |\n|---|---|\n| {title} | {url} |\n"


def content(title: str) -> str:
    return (f"# {title} — Content\n\nThis description explains the purpose of the documentation area.\n\n"
            "Section breakdown:\n- **Guide** — 1 pages\n\n"
            "*Last refreshed 2026-12-30: 1 pages in 1 sections (counts from the live source).*\n")


def active(slug: str) -> str:
    return f"| 1 | ✅ | {slug} | [folder]({slug}/) | Documentation area for specific developer tasks. |\n"


def archive(slug: str) -> str:
    return f"- [{slug}]({slug}/) — kept as an archived snapshot\n"


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for slug, title, url in [("current", "Current page", PAGE), ("historical", "Historical page", OLD_PAGE)]:
            p = self.root / slug
            p.mkdir()
            (p / "index.md").write_text(index(title, url), encoding="utf-8")
            (p / "content.md").write_text(content(title), encoding="utf-8")
        (self.root / LIST_NAME).write_text(active("current") + archive("historical"), encoding="utf-8")

    def test_archive_counts(self):
        self.assertEqual(archive_counts(self.root), {"historical": 1})
        path = self.root / LIST_NAME
        path.write_text(active("current") + archive("historical") * 2, encoding="utf-8")
        self.assertEqual(archive_counts(self.root)["historical"], 2)

    def test_catalog_accepts_archive_and_rejects_duplicate_membership(self):
        with patch.object(check_catalog, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_catalog.main(), 0)
            path = self.root / LIST_NAME
            path.write_text(active("current") + active("historical") + archive("historical"), encoding="utf-8")
            self.assertEqual(check_catalog.main(), 1)

    def test_warns_when_description_omits_largest_section(self):
        (self.root / "current" / "index.md").write_text(
            f"# Index\n\n## Small API (1 pages)\n\n| One | {HOST}/docs/1.md |\n\n"
            f"## Salesforce Big Topic Developer Guide (2 pages)\n\n| Two | {HOST}/docs/2.md |\n| Three | {HOST}/docs/3.md |\n",
            encoding="utf-8")
        cpath = self.root / "current" / "content.md"
        cpath.write_text(content("Current").replace(": 1 pages", ": 3 pages"), encoding="utf-8")
        with patch.object(check_catalog, "ROOT", self.root):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(check_catalog.main(), 0)
            self.assertEqual(out.getvalue().count("does not name the largest section"), 2)
            path = self.root / LIST_NAME
            path.write_text(path.read_text(encoding="utf-8").replace("specific developer tasks", "Big Topic tasks"), encoding="utf-8")
            cpath.write_text(cpath.read_text(encoding="utf-8").replace("documentation area", "Big Topic area"), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(check_catalog.main(), 0)
            self.assertIn("0 warnings", out.getvalue())

    def test_search_does_not_return_archive_without_opt_in_or_match_host_only(self):
        with patch.object(find, "ROOT", self.root):
            self.assertEqual([x[0] for x in find.search(["page"])], ["current"])
            self.assertEqual([x[0] for x in find.search(["page"], include_archived=True)], ["current", "historical"])
            self.assertEqual([x[0] for x in find.search(["page"], area="historical")], ["historical"])
            self.assertEqual(list(find.search(["developer.salesforce.com"])), [])
            with self.assertRaises(SystemExit):
                list(find.search([" "]))
            with self.assertRaises(SystemExit):
                list(find.search(["page"], area="../outside"))

    def test_ranked_search_prioritizes_reference_over_legacy(self):
        path = self.root / "current" / "index.md"
        path.write_text("# Index\n\n## Guide (3 pages)\n"
                        f"| Create an Agent Without Using Agent Script (Legacy) | {HOST}/docs/legacy.md |\n"
                        f"| Agent Script Blocks | {HOST}/docs/blocks.md |\n"
                        f"| Agent Script | {HOST}/docs/agent-script.md |\n", encoding="utf-8")
        with patch.object(find, "ROOT", self.root):
            results = find.ranked_search(["Agent Script"])
            self.assertEqual([x[2] for x in results],
                             ["Agent Script", "Agent Script Blocks", "Create an Agent Without Using Agent Script (Legacy)"])
            self.assertEqual(len(find.ranked_search(["legacy"])), 1)

    def test_view_cannot_silently_rely_on_archived_only_page(self):
        views = self.root / "views"
        views.mkdir()
        (views / "test.md").write_text(f"[Old]({OLD_PAGE})\n", encoding="utf-8")
        with patch.object(check_views, "ROOT", self.root), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_views.main(), 1)
            (views / "test.md").write_text(f"[New]({PAGE})\n", encoding="utf-8")
            self.assertEqual(check_views.main(), 0)

    def test_help_links_must_be_listed(self):
        good = "https://help.salesforce.com/s/articleView?id=ind.known.htm&type=5"
        bad = "https://help.salesforce.com/s/articleView?id=ind.unknown.htm&type=5"
        text = f"[a]({good}) [b]({bad}) [c](https://help.salesforce.com/s/)"
        self.assertEqual(check_views.unlisted_help_links(text, {"ind.known.htm"}),
                         ["https://help.salesforce.com/s/", bad])

    def test_reject_invalid_aggregate(self):
        for text in ["<html>error</html>", area("current") * 2,
                     "- [bad](https://example.com/docs/llms-bad.txt)"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                refresh.read_areas(text)

    def test_source_validation(self):
        areas = refresh.read_areas(area("current"))
        valid = f"# Current\n\n## Guide\n\n- [Example]({PAGE})\n"
        self.assertEqual(refresh.validate_sources(areas, {"current": valid})["current"][1][0][1][0][1], PAGE)
        for text in ["<html>error</html>", f"- [Ungrouped]({PAGE})", valid + "- [Broken](not closed",
                     valid.replace(HOST, "https://example.com")]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                refresh.validate_sources(areas, {"current": text})

    def test_missing_source_prevents_any_writes(self):
        source = self.root / "sources"
        source.mkdir()
        (source / "llms.txt").write_text(area("current") + area("second"), encoding="utf-8")
        (source / "llms-current.txt").write_text(f"## Guide\n- [Example]({PAGE})\n", encoding="utf-8")
        before = (self.root / "current" / "index.md").read_bytes()
        with patch.object(refresh, "ROOT", self.root), patch.object(refresh, "LIST_FILE", self.root / LIST_NAME), \
                patch("sys.argv", ["refresh_from_llms.py", "--source-dir", str(source), "--date", "2026-12-30"]):
            with self.assertRaises(FileNotFoundError):
                refresh.main()
        self.assertEqual((self.root / "current" / "index.md").read_bytes(), before)

    def test_large_area_removal_requires_explicit_review(self):
        source = self.root / "sources"
        source.mkdir()
        (self.root / LIST_NAME).write_text(active("current") + active("historical"), encoding="utf-8")
        (source / "llms.txt").write_text(area("current"), encoding="utf-8")
        (source / "llms-current.txt").write_text(f"## Guide\n- [Example]({PAGE})\n", encoding="utf-8")
        before = (self.root / LIST_NAME).read_bytes()
        with patch.object(refresh, "ROOT", self.root), patch.object(refresh, "LIST_FILE", self.root / LIST_NAME), \
                patch("sys.argv", ["refresh_from_llms.py", "--source-dir", str(source), "--date", "2026-12-30"]):
            with self.assertRaisesRegex(ValueError, "previous active areas disappeared"):
                refresh.main()
        self.assertEqual((self.root / LIST_NAME).read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
