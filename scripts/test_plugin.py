#!/usr/bin/env python3
"""The Claude and Codex manifests must describe the same plugin and point at files that exist."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ("name", "description", "author", "homepage", "repository", "keywords")


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class PluginTest(unittest.TestCase):
    def setUp(self) -> None:
        self.claude = load(".claude-plugin/plugin.json")
        self.codex = load(".codex-plugin/plugin.json")

    def test_manifests_agree(self) -> None:
        for field in SHARED:
            self.assertEqual(self.claude[field], self.codex[field], field)

    def test_claude_manifest_has_no_fixed_version(self) -> None:
        self.assertNotIn("version", self.claude)
        self.assertRegex(self.codex["version"], r"^\d+\.\d+\.\d+$")

    def test_marketplaces_list_the_plugin(self) -> None:
        for path in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
            self.assertEqual([p["name"] for p in load(path)["plugins"]], [self.codex["name"]], path)

    def test_both_start_the_same_server_file(self) -> None:
        claude_server = self.claude["mcpServers"]["salesforce-docs"]
        codex_server = load(self.codex["mcpServers"])["mcpServers"]["salesforce-docs"]
        for server in (claude_server, codex_server):
            # A TRANSPORT=http left in the user's environment would otherwise start an HTTP server.
            self.assertEqual(server["env"], {"TRANSPORT": "stdio"})
        claude, codex = claude_server["args"][0], codex_server["args"][0]
        self.assertEqual(claude.replace("${CLAUDE_PLUGIN_ROOT}/", "./"), codex)
        self.assertTrue((ROOT / codex).is_file())

    def test_every_skill_has_matching_name(self) -> None:
        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            self.assertIn(f"\nname: {skill.parent.name}\n", skill.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
