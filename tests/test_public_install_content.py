"""Check what a client loads from an install, not unrelated repository files."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.check_public_install import check_content

RELEASE = {"type": "github-release", "releaseTag": "example-v1"}
CLIENTS = ("gemini", "qwen")


class InstalledContentTests(unittest.TestCase):
    def check(self, client, record=RELEASE, installed="{}", extra=None):
        with tempfile.TemporaryDirectory() as folder:
            main, root = Path(folder, "main"), Path(folder, "installed")
            main.mkdir()
            root.mkdir()
            (main / f"{client}-extension.json").write_text("{}")
            (main / "README.md").write_text("newer")
            if installed is not None:
                (root / f"{client}-extension.json").write_text(installed)
            (root / f".{client}-extension-install.json").write_text(json.dumps(record))
            if extra:
                (root / extra).parent.mkdir(parents=True, exist_ok=True)
                (root / extra).write_text("extra content")
            return check_content(client, main, root)

    def test_unrelated_differences_pass_with_and_without_a_release(self):
        for client in CLIENTS:
            with self.subTest(client=client):
                self.assertEqual(self.check(client), "github-release example-v1")
                self.assertEqual(self.check(client, record={"type": "git"}), "git")

    def test_missing_or_changed_manifest_names_the_file_and_release(self):
        for client in CLIENTS:
            for installed in (None, '{"version": "0"}'):
                with self.subTest(client=client, installed=installed), self.assertRaisesRegex(
                    ValueError, f"{client}-extension.json installed from github-release example-v1 differs"
                ):
                    self.check(client, installed=installed)

    def test_release_without_tag_is_not_a_git_fallback(self):
        with self.assertRaisesRegex(ValueError, "missing release tag"):
            self.check("qwen", record={"type": "github-release"})

    def test_other_loaded_content_is_named(self):
        common = (
            "hooks/hooks.json",
            "commands/example.md",
            "skills/example/SKILL.md",
            "agents/example.md",
            "policies/example.toml",
        )
        client_content = {
            "gemini": ("GEMINI.md",),
            "qwen": ("QWEN.md", "AGENTS.md", "workflows/example.js", "plugin.json"),
        }
        for client, extra in client_content.items():
            for path in common + extra:
                name = path.split("/")[0]
                with self.subTest(client=client, path=path), self.assertRaisesRegex(
                    ValueError, f"Unexpected {name} installed from github-release example-v1"
                ):
                    self.check(client, extra=path)
