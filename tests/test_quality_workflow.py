"""Exercise the reusable quality workflow's shell argument boundary."""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

WORKFLOW = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "reusable-hermes-quality.yml"
)


class QualityWorkflowTests(unittest.TestCase):
    def test_gate_runner_is_one_python_script_path(self):
        step = WORKFLOW.read_text(encoding="utf-8").split("Run declared full gate\n", 1)[1]
        self.assertIn("HERMES_GATE_RUNNER: ${{ inputs.gate-runner }}", step)
        command = re.search(r"^        run: (.+)$", step, re.MULTILINE)
        self.assertIsNotNone(command)
        with tempfile.TemporaryDirectory() as directory:
            runner = "- gate runner.py"
            (Path(directory) / runner).write_text(
                "import sys\nprint(sys.argv[1:])\n", encoding="utf-8"
            )
            result = subprocess.run(
                ["bash", "-eu", "-c", command[1]],
                cwd=directory,
                env={**os.environ, "HERMES_GATE_RUNNER": runner},
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "['full']")
