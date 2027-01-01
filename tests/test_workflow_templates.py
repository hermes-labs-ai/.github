"""Check the copyable templates with only the standard library and Bash."""

import json
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "workflow-templates"
CASES = {
    "instruction-check": ("lintlang", ["AGENTS.md", "CLAUDE.md"]),
    "evaluation-coverage": ("eval-coverage-check-action", ["evals/planned.json", "evals/run.json"]),
    "search-coverage": ("supersearch", [f"search/{name}.json" for name in ("baseline", "previous", "latest")]),
}


class WorkflowTemplateTests(unittest.TestCase):
    def test_manual_checks_are_pinned_and_documented(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name, (action, inputs) in CASES.items():
            with self.subTest(name=name):
                path = TEMPLATES / f"{name}.yml"
                self.assertIn(f"({path.relative_to(ROOT).as_posix()})", readme)
                text = path.read_text(encoding="utf-8")
                metadata = json.loads(path.with_suffix(".properties.json").read_text(encoding="utf-8"))
                self.assertTrue(metadata["description"].strip())
                self.assertEqual(text.splitlines()[0], "name: " + metadata["name"])
                self.assertEqual(text.split("on:\n")[1].split("jobs:")[0].strip(),
                                 "  workflow_dispatch:\n\npermissions:\n  contents: read".strip())
                self.assertIn("persist-credentials: false", text)
                uses = re.findall(r"uses: (\S+)", text)
                self.assertEqual([ref.split("@")[0] for ref in uses],
                                 ["actions/checkout", f"hermes-labs-ai/{action}"])
                for ref in uses:
                    self.assertRegex(ref, r"@[a-f0-9]{40}$")
                for filename in inputs:
                    self.assertIn(filename, text.split(uses[-1])[1])

    def test_missing_empty_and_ready_inputs(self):
        for name, (_, inputs) in CASES.items():
            text = (TEMPLATES / f"{name}.yml").read_text(encoding="utf-8")
            script = textwrap.dedent(text.split("run: |\n")[1].split("\n      - name:")[0])
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                summary = Path(directory) / "summary"

                def run():
                    summary.write_text("", encoding="utf-8")
                    return subprocess.run(
                        ["bash", "-eo", "pipefail", "-c", script],
                        env={"GITHUB_STEP_SUMMARY": str(summary)},
                        cwd=directory, capture_output=True, timeout=10,
                    ).returncode

                for filename in inputs:
                    file = Path(directory) / filename
                    file.parent.mkdir(parents=True, exist_ok=True)
                    for state in ("missing", "empty"):
                        if state == "empty":
                            file.touch()
                        self.assertEqual(run(), 1)
                        self.assertIn(f"Add a nonempty {filename} ", summary.read_text())
                    file.write_text("fixture", encoding="utf-8")
                self.assertEqual(run(), 0)
                self.assertEqual(summary.read_text(), "")
