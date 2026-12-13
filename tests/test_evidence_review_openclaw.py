"""Keep the OpenClaw bundle tied to the approved read-only MCP endpoint."""

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "plugins" / "evidence-review-openclaw"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class OpenClawEvidenceReviewTest(unittest.TestCase):
    def test_bundle_contains_only_metadata_https_transport_and_mit_notice(self) -> None:
        files = {path.relative_to(BUNDLE).as_posix() for path in BUNDLE.rglob("*") if path.is_file()}
        self.assertEqual(files, {".codex-plugin/plugin.json", ".mcp.json", "LICENSE", "README.md"})
        self.assertEqual((BUNDLE / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

        canonical = load(ROOT / "plugins" / "evidence-review" / ".codex-plugin" / "plugin.json")
        canonical.pop("mcpServers")
        self.assertEqual(load(BUNDLE / ".codex-plugin" / "plugin.json"), canonical)

        registry = load(ROOT / "registry" / "evidence-review" / "server.json")
        self.assertEqual(
            load(BUNDLE / ".mcp.json"),
            {"mcpServers": {"evidence-review": registry["remotes"][0]}},
        )
