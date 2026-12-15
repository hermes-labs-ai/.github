"""Contract tests for the portable Evidence Review plugin bundle.

The bundle must stay a thin client for the endpoint in
registry/evidence-review/server.json: one remote HTTPS server per host manifest,
the four read-only tools, and nothing that runs locally or adds model context.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "plugins" / "evidence-review"
ANTIGRAVITY = ROOT / "plugins" / "evidence-review-antigravity"
SERVER = ROOT / "registry" / "evidence-review" / "server.json"
GEMINI = ROOT / "gemini-extension.json"

TOOLS = ["get_evidence_review", "check_evidence_review_brief", "suggest_evidence_review_scope", "assess_evidence_coverage"]
MANIFESTS = {
    "claude": BUNDLE / ".claude-plugin" / "plugin.json",
    "codex": BUNDLE / ".codex-plugin" / "plugin.json",
    "copilot": BUNDLE / "plugin.json",
}
# The only host-specific key each manifest may add to the shared remote server.
ALLOWLIST_KEY = {"claude": None, "codex": "enabled_tools", "copilot": "tools"}
EXPECTED_FILES = {
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "plugin.json",
    "mcp.json",
    "README.md",
    "LICENSE",
}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class EvidenceReviewPluginTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = load(SERVER)
        self.url = self.server["remotes"][0]["url"]

    def test_bundle_contains_only_manifests_readme_and_license(self) -> None:
        files = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*") if p.is_file()}
        self.assertEqual(files, EXPECTED_FILES)

    def test_license_travels_with_subdirectory_installs(self) -> None:
        # Hosts copy only the plugin subdirectory, so the repository MIT notice must be in it.
        self.assertEqual((BUNDLE / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_endpoint_is_the_listed_https_remote(self) -> None:
        self.assertEqual(self.url, "https://hermes-labs.ai/api/mcp")
        self.assertEqual(self.server["remotes"][0]["type"], "streamable-http")
        gemini = load(GEMINI)["mcpServers"]["evidence-review"]
        self.assertEqual(gemini["url"], self.url)
        self.assertEqual(gemini["includeTools"], TOOLS)

    def test_kimi_is_a_remote_only_adapter(self) -> None:
        manifest = load(ROOT / "kimi.plugin.json")
        self.assertEqual(manifest["name"], "hermes-evidence-review")
        self.assertEqual(manifest["version"], self.server["version"])
        self.assertEqual(manifest["mcpServers"], {"evidence-review": {"url": self.url}})
        self.assertEqual(
            set(manifest),
            {"name", "version", "description", "author", "homepage", "license",
             "keywords", "interface", "mcpServers"},
        )
        for path in ("SKILL.md", "agents", "skills"):
            self.assertFalse((ROOT / path).exists(), path)

    def test_antigravity_is_a_remote_only_adapter(self) -> None:
        manifest = load(ANTIGRAVITY / "plugin.json")
        self.assertEqual(manifest["version"], self.server["version"])
        self.assertEqual(manifest["name"], "evidence-review")
        self.assertEqual(manifest["author"]["name"], "Hermes Labs")
        self.assertEqual(
            load(ANTIGRAVITY / "mcp_config.json"),
            {"mcpServers": {"evidence": {"serverUrl": self.url, "enabledTools": TOOLS}}},
        )
        files = [path for path in ANTIGRAVITY.rglob("*") if path.is_file()]
        self.assertEqual(
            {path.relative_to(ANTIGRAVITY).as_posix() for path in files},
            {"plugin.json", "mcp_config.json", "README.md", "LICENSE", "assets/evidence-review.png"},
        )
        self.assertFalse(any(path.stat().st_mode & 0o111 for path in files))
        self.assertEqual((ANTIGRAVITY / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
        approved_logo = ROOT / "examples" / "evidence-review-dify" / "_assets" / "evidence-review.png"
        self.assertEqual((ANTIGRAVITY / manifest["logo"]).read_bytes(), approved_logo.read_bytes())

    def test_manifests_share_identity_and_version(self) -> None:
        manifests = {host: load(path) for host, path in MANIFESTS.items()}
        for host, manifest in manifests.items():
            with self.subTest(host=host):
                self.assertEqual(manifest["name"], "evidence-review")
                self.assertEqual(manifest["version"], self.server["version"])
                self.assertIn("read-only", manifest["description"])
                self.assertEqual(
                    set(manifest),
                    {"name", "version", "description", "author", "homepage",
                     "repository", "license", "keywords", "mcpServers"},
                )
                for key in ("skills", "hooks", "commands", "agents", "lspServers", "apps"):
                    self.assertNotIn(key, manifest)
        identity = {k: v for k, v in manifests["claude"].items() if k != "mcpServers"}
        for manifest in manifests.values():
            self.assertEqual({k: v for k, v in manifest.items() if k != "mcpServers"}, identity)

    def test_each_host_connects_only_to_the_remote_server(self) -> None:
        for host, path in MANIFESTS.items():
            with self.subTest(host=host):
                servers = load(path)["mcpServers"]
                self.assertIsInstance(servers, dict, "inline config only; no .mcp.json")
                self.assertEqual(list(servers), ["evidence-review"])
                server = servers["evidence-review"]
                key = ALLOWLIST_KEY[host]
                expected = {"type", "url"} | ({key} if key else set())
                self.assertEqual(set(server), expected)
                self.assertEqual(server["type"], "http")
                self.assertEqual(server["url"], self.url)
                if key:
                    self.assertEqual(server[key], TOOLS)

    def test_droid_uses_same_public_read_only_endpoint(self) -> None:
        config = load(BUNDLE / "mcp.json")
        self.assertEqual(config, {"mcpServers": {"evidence-review": {
            "type": "http", "url": self.url,
        }}})

    def test_no_auto_loaded_config_or_executables(self) -> None:
        # Copilot CLI auto-loads .mcp.json and would override its tool list.
        for name in (".mcp.json", "hooks", "skills", "commands", "agents", "scripts"):
            self.assertFalse((BUNDLE / name).exists(), name)
        for path in BUNDLE.rglob("*"):
            if path.is_file():
                self.assertFalse(path.stat().st_mode & 0o111, path)

    def test_readme_names_the_native_install_routes(self) -> None:
        readme = (BUNDLE / "README.md").read_text(encoding="utf-8")
        for command in (
            "claude plugin install evidence-review@hermes-labs",
            "copilot plugin install evidence-review@hermes-labs-copilot",
            "codex plugin add evidence-review@hermes-labs",
            "droid plugin install evidence-review@plugins --scope user",
        ):
            self.assertIn(command, readme)
        for tool in TOOLS:
            self.assertIn(f"`{tool}`", readme)


if __name__ == "__main__":
    unittest.main()
