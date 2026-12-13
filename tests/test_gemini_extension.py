"""Contract tests for the root Gemini CLI extension manifest.

The extension must stay a thin client for the Evidence Review endpoint listed in
registry/evidence-review/server.json: one remote server, the four read-only tools,
and nothing that runs locally or adds model context.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "gemini-extension.json"
QWEN_MANIFEST = ROOT / "qwen-extension.json"
SERVER = ROOT / "registry" / "evidence-review" / "server.json"
PUBLISH_WORKFLOW = ROOT / ".github" / "workflows" / "publish-evidence-review.yml"
README = ROOT / "README.md"

TOOLS = ["get_evidence_review", "check_evidence_review_brief", "suggest_evidence_review_scope", "assess_evidence_coverage"]
INSTALL = "gemini extensions install https://github.com/hermes-labs-ai/.github"


class GeminiExtensionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.server = json.loads(SERVER.read_text(encoding="utf-8"))

    def test_identity_follows_the_registry_listing(self) -> None:
        self.assertEqual(set(self.manifest), {"name", "version", "description", "mcpServers"})
        self.assertRegex(self.manifest["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertEqual(self.manifest["version"], self.server["version"])
        self.assertIn("read-only", self.manifest["description"].lower())

    def test_single_remote_server_matches_the_listed_endpoint(self) -> None:
        servers = self.manifest["mcpServers"]
        self.assertEqual(list(servers), ["evidence-review"])
        # Gemini policy rules split MCP tool names at the first underscore after "mcp_".
        self.assertNotIn("_", "".join(servers))
        remote = self.server["remotes"][0]
        self.assertEqual(remote["type"], "streamable-http")
        config = servers["evidence-review"]
        self.assertEqual(set(config), {"url", "type", "timeout", "includeTools"})
        self.assertEqual(config["url"], remote["url"])
        self.assertEqual(config["type"], "http")

    def test_only_the_four_checked_read_only_tools_are_exposed(self) -> None:
        config = self.manifest["mcpServers"]["evidence-review"]
        self.assertEqual(sorted(config["includeTools"]), sorted(TOOLS))
        workflow = PUBLISH_WORKFLOW.read_text(encoding="utf-8")
        for tool in TOOLS:
            self.assertIn(f'"{tool}"', workflow)
        self.assertIn(".annotations.readOnlyHint == true", workflow)

    def test_registry_guard_requires_the_same_release_and_exercises_coverage(self) -> None:
        workflow = PUBLISH_WORKFLOW.read_text(encoding="utf-8")
        names = re.search(r"\(\[\$tools\[\]\.name\] \| sort\) == \[(.*?)\]", workflow, re.S)
        self.assertIsNotNone(names)
        self.assertEqual(re.findall(r'"([a-z_]+)"', names.group(1)), sorted(TOOLS))
        self.assertIn(".result.serverInfo.version == $manifest[0].version", workflow)
        self.assertIn('"name":"assess_evidence_coverage"', workflow)
        self.assertIn('"observed_passes":1', workflow)
        self.assertIn('.pass_rate_bounds == {"minimum":0.2,"maximum":1}', workflow)
        self.assertIn(".coverage == 0.2 and .missing_cases == 4", workflow)

    def test_qwen_uses_its_native_http_transport_with_the_same_read_only_scope(self) -> None:
        manifest = json.loads(QWEN_MANIFEST.read_text(encoding="utf-8"))
        server = self.manifest["mcpServers"]["evidence-review"]
        self.assertEqual(
            manifest,
            {
                **self.manifest,
                "mcpServers": {
                    "evidence-review": {
                        "httpUrl": self.server["remotes"][0]["url"],
                        "timeout": server["timeout"],
                        "includeTools": TOOLS,
                    },
                },
            },
        )
        readme = README.read_text(encoding="utf-8")
        self.assertIn("qwen extensions install https://github.com/hermes-labs-ai/.github", readme)
        self.assertIn(f"qwen extensions uninstall {manifest['name']}", readme)

    def test_no_local_execution_or_injected_context(self) -> None:
        for path in ("hooks", "commands", "skills", "agents", "policies", "GEMINI.md"):
            self.assertFalse((ROOT / path).exists(), path)

    def test_readme_documents_install_and_removal(self) -> None:
        readme = README.read_text(encoding="utf-8")
        self.assertIn(INSTALL, readme)
        self.assertIn(f"gemini extensions uninstall {self.manifest['name']}", readme)
        for tool in TOOLS:
            self.assertIn(f"`{tool}`", readme)


if __name__ == "__main__":
    unittest.main()
