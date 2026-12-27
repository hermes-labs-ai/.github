"""Contract tests for the client chooser and the guidance it leads to."""

from __future__ import annotations

import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
PLUGIN = (ROOT / "plugins" / "evidence-review" / "README.md").read_text(encoding="utf-8")
PROFILE = (ROOT / "profile" / "README.md").read_text(encoding="utf-8")
CHOOSER = README.split("### Choose your client\n", 1)[1].split("\n### ", 1)[0]
HOSTED = {
    "Gemini CLI", "Google Antigravity", "Kimi Code", "Claude Code", "Codex", "GitHub Copilot CLI", "Factory Droid",
    "Qwen Code", "Kiro", "T3 Code", "OpenClaw", "Visual Studio Marketplace", "Open VSX",
}


def links(markdown: str) -> dict[str, str]:
    return dict(re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", markdown))


def anchors(path: Path) -> set[str]:
    headings = re.findall(r"^#{1,6} (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-") for heading in headings}


class ClientChooserTest(unittest.TestCase):
    def test_every_client_is_in_the_row_for_its_route(self) -> None:
        rows = [line for line in CHOOSER.splitlines() if line.startswith("| ")][2:]
        hosted = links("\n".join(row for row in rows if row.startswith("| Hosted MCP server |")))
        self.assertLessEqual(HOSTED, set(hosted))
        offline = links("\n".join(row for row in rows if row.startswith("| Offline skill |")))
        self.assertEqual(offline, {"Codex without MCP": "examples/six-skills/"})

    def test_local_routes_open_existing_instructions(self) -> None:
        for label, target in links(CHOOSER).items():
            if target.startswith("https://"):
                continue
            with self.subTest(client=label):
                path, _, anchor = target.partition("#")
                guide = ROOT / path / "README.md"
                self.assertTrue(guide.is_file(), target)
                if anchor:
                    self.assertIn(anchor, anchors(guide))

    def test_registry_listing_is_the_public_entry_and_the_json_is_the_source(self) -> None:
        public = links(PROFILE)["MCP Registry listing"]
        self.assertTrue(public.startswith("https://registry.modelcontextprotocol.io/"))
        self.assertEqual(links(PLUGIN)["MCP Registry listing"], public)
        self.assertEqual(links(README)["public registry entry"], public)
        self.assertEqual(links(README)["source manifest"], "registry/evidence-review/server.json")
        self.assertTrue(links(PLUGIN)["source manifest"].endswith("/registry/evidence-review/server.json"))

    def test_unattended_examples_allow_only_the_coverage_check(self) -> None:
        server, config = next(iter(json.loads((ROOT / "gemini-extension.json").read_text())["mcpServers"].items()))
        self.assertIn("assess_evidence_coverage", config["includeTools"])
        rules = tomllib.loads(README.split("```toml\n", 1)[1].split("```", 1)[0])["rule"]
        self.assertEqual(rules, [{
            "mcpName": server, "toolName": "assess_evidence_coverage", "decision": "allow",
            "priority": 200, "interactive": False,
        }])
        self.assertEqual(
            re.findall(r"--allowed-tools ([\w-]+)", README), [f"mcp__{server}__assess_evidence_coverage"]
        )


if __name__ == "__main__":
    unittest.main()
