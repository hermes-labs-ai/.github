"""Keep the Herdr replay an explicitly opened local pane."""

from pathlib import Path
import runpy
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "plugins" / "little-canary-herdr" / "herdr-plugin.toml"
PACKAGE_METADATA = {
    "id",
    "name",
    "version",
    "min_herdr_version",
    "description",
    "platforms",
}


def load_tests(loader, tests, pattern):
    """Include the standalone popup suite in repository test discovery."""
    suite = runpy.run_path(str(MANIFEST.with_name("test_replay.py")))
    tests.addTests(loader.loadTestsFromTestCase(suite["ReplayTest"]))
    return tests


class LittleCanaryHerdrManifestTest(unittest.TestCase):
    def test_replay_declares_only_one_manual_popup(self) -> None:
        with MANIFEST.open("rb") as source:
            manifest = tomllib.load(source)

        self.assertEqual(manifest["id"], "hermes-labs.little-canary")
        self.assertEqual(set(manifest) - PACKAGE_METADATA, {"panes"})
        self.assertEqual(len(manifest["panes"]), 1)
        pane = manifest["panes"][0]
        self.assertEqual((pane["id"], pane["placement"]), ("replay", "popup"))
        self.assertEqual(pane["command"], ["python3", "-I", "replay.py"])
