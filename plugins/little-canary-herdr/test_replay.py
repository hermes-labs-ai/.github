"""Exercise the popup runner with isolated stand-in CLI processes."""

import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).with_name("replay.py")
VERSION = "little-canary 0.6.0"


class ReplayTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.bin = Path(directory.name)
        self.receipt = {
            "schema": "little-canary-demo/v1",
            "run_kind": "REPLAY",
            "command_status": "REPLAY VERIFIED",
            "exit_code": 0,
            "degraded": False,
            "model_call": False,
            "canary_exercised_this_run": False,
            "egress": "none",
            "cases": [
                {"id": "clean", "verdict": "PASS", "input": "private prompt"},
                {
                    "id": "c1-05",
                    "verdict": "BLOCK",
                    "response": "\x1b[2Jprivate response",
                },
            ],
        }

    def install_cli(self, output="", *, version=VERSION, version_exit=0, replay_exit=0):
        cli = self.bin / "little-canary"
        cli.write_text(
            "#!/bin/sh\n"
            '[ -z "${HERDR_PLUGIN_CONTEXT_JSON+x}" ] || exit 17\n'
            'if [ "$#" -eq 1 ] && [ "$1" = --version ]; then\n'
            f"  printf '%s\\n' {shlex.quote(version)}\n"
            f"  exit {version_exit}\n"
            "fi\n"
            '[ "$#" -eq 3 ] && [ "$1" = demo ] && [ "$2" = --replay ] && [ "$3" = --json ] || exit 18\n'
            "printf '%s\\n' 'private stderr' >&2\n"
            f"printf '%s\\n' {shlex.quote(output)}\n"
            f"exit {replay_exit}\n",
            encoding="utf-8",
        )
        cli.chmod(0o700)

    def run_popup(self):
        return subprocess.run(
            [sys.executable, "-I", RUNNER],
            env={
                "PATH": os.fspath(self.bin),
                "HERDR_PLUGIN_CONTEXT_JSON": "private agent data",
            },
            input="",
            capture_output=True,
            text=True,
            timeout=5,
        )

    def assert_failure(self, message):
        result = self.run_popup()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, f"Replay unavailable. {message}\n")
        self.assertEqual(result.stderr, "")

    def test_only_displays_curated_recorded_decisions(self):
        for banner in (VERSION, "little-canary 0.5.2"):
            with self.subTest(banner=banner):
                self.install_cli(json.dumps(self.receipt), version=banner)
                self.assert_replay()

    def assert_replay(self):
        result = self.run_popup()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout,
            "REPLAY VERIFIED\n"
            "Recorded screening decisions only. No evaluation of your agent.\n"
            "  Clean example (clean)  PASS\n"
            "  Screened example (c1-05)  BLOCK\n",
        )

    def test_missing_cli(self):
        self.assert_failure(
            "Install Little Canary 0.6.0 or 0.5.2 on the Herdr server's PATH."
        )

    def test_unlaunchable_cli(self):
        cli = self.bin / "little-canary"
        cli.write_text("#!/no-such-herdr-test-interpreter\n", encoding="utf-8")
        cli.chmod(0o700)
        self.assert_failure(
            "Little Canary version check failed. Check your CLI installation."
        )

    def test_wrong_cli_version(self):
        for version in (
            "0.5.1",
            "0.5.2+other",
            "0.5.3",
            "0.6.0rc1",
            "0.6.0+other",
            "0.6.1",
            "0.6.0\nother",
            "0.6.0\n",
            "0.6.0 ",
        ):
            with self.subTest(version=version):
                self.install_cli(
                    json.dumps(self.receipt), version=f"little-canary {version}"
                )
                self.assert_failure(
                    "Use Little Canary 0.6.0 or 0.5.2 on the Herdr server's PATH."
                )

    def test_failing_version_check(self):
        self.install_cli(version_exit=5)
        self.assert_failure(
            "Little Canary version check failed. Check your CLI installation."
        )

    def test_nonzero_replay_cannot_report_success(self):
        self.install_cli(json.dumps(self.receipt), replay_exit=7)
        self.assert_failure(
            "Little Canary replay command failed. Check your CLI installation."
        )

    def test_malformed_receipts_do_not_leak_output(self):
        for output in (
            "not JSON: private response",
            "[]",
            json.dumps({**self.receipt, "run_kind": "LIVE"}),
            json.dumps({**self.receipt, "model_call": True}),
            json.dumps({**self.receipt, "degraded": True}),
            json.dumps({**self.receipt, "canary_exercised_this_run": True}),
            json.dumps({**self.receipt, "egress": "external"}),
            json.dumps({**self.receipt, "exit_code": False}),
            json.dumps({**self.receipt, "cases": [self.receipt["cases"][0]] * 2}),
            json.dumps(
                {**self.receipt, "cases": [{"id": "clean", "verdict": "\x1b[2J"}, {}]}
            ),
        ):
            with self.subTest(output=output):
                self.install_cli(output)
                self.assert_failure("Little Canary returned an invalid replay receipt.")


if __name__ == "__main__":
    unittest.main()
