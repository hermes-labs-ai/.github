"""Verify the fixed report and the manual popup's recorded output."""

import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent


class ReplayTest(unittest.TestCase):
    def run_replay(self, directory):
        return subprocess.run(
            [sys.executable, "-I", directory / "replay.py"],
            env={"HERDR_PLUGIN_CONTEXT_JSON": "unrelated workspace content"},
            input="",
            capture_output=True,
            text=True,
            timeout=5,
        )

    def test_manifest_declares_only_a_manual_popup(self):
        with (PLUGIN / "herdr-plugin.toml").open("rb") as source:
            manifest = tomllib.load(source)
        self.assertEqual(manifest["id"], "hermes-labs.rubric-junit")
        metadata = {
            "id",
            "name",
            "version",
            "min_herdr_version",
            "description",
            "platforms",
        }
        self.assertEqual(set(manifest) - metadata, {"panes"})
        (pane,) = manifest["panes"]
        self.assertEqual((pane["id"], pane["placement"]), ("replay", "popup"))
        self.assertEqual(pane["command"], ["python3", "-I", "replay.py"])

    def test_reads_the_bundled_report_and_labels_saved_statuses(self):
        result = self.run_replay(PLUGIN)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout,
            "1 passed  |  1 skipped  |  0 failures\n"
            "\n"
            "PASS  candidate\n"
            "HOLD  fallback (JUnit skip)\n"
            "      Assessment held because source coverage was partial.\n"
            "\n"
            "Saved exit codes\n"
            "  Hermes Rubric v1.3.2 producer   1  Policy held\n"
            "  JUnit Report Action v6.7.1      0  Report succeeded\n"
            "\n"
            "The workflow job running the producer gates CI.\n",
        )

    def test_rejects_missing_or_modified_reports(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            shutil.copyfile(PLUGIN / "replay.py", directory / "replay.py")
            for data in (None, (PLUGIN / "assessment.xml").read_bytes() + b"\n"):
                with self.subTest(missing=data is None):
                    if data is not None:
                        (directory / "assessment.xml").write_bytes(data)
                    result = self.run_replay(directory)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(
                        result.stdout,
                        "Replay unavailable. The bundled report is missing or has changed.\n",
                    )
