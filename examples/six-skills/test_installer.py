"""Offline tests using a synthetic project and a disposable manifest."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class InstallerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.script = root / "install-exchange.py"
        shutil.copyfile(Path(__file__).with_name(self.script.name), self.script)
        self.project = root / "project"
        self.skill = self.project / ".agents" / "skills" / "test-skill" / "SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_bytes(b"sample")
        record = {
            "slug": "example", "manifest": "Test Skill", "computed_hash": "a" * 64,
            "file_sha256": {"SKILL.md": hashlib.sha256(b"sample").hexdigest()},
        }
        (root / "exchange.json").write_text(json.dumps({"results": [record]}))
        entry = {
            "source": "agentskillexchange/skills", "sourceType": "github",
            "skillPath": "skills/example/SKILL.md", "computedHash": "a" * 64,
        }
        self.lock = self.project / "skills-lock.json"
        self.lock.write_text(json.dumps({"version": 1, "skills": {"Test Skill": entry}}, indent=2) + "\n")

    def invoke(self, *options):
        return subprocess.run([sys.executable, "-I", self.script, self.project, *options],
                              capture_output=True, text=True, timeout=5)

    def test_refuses_existing_destination(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Choose a new project directory", result.stderr)
        self.assertEqual(self.skill.read_bytes(), b"sample")

    def test_refuses_edited_skill(self):
        self.skill.write_bytes(b"edited")
        self.assertNotEqual(self.invoke("--remove").returncode, 0)
        self.assertEqual(self.skill.read_bytes(), b"edited")
        self.assertTrue(self.lock.exists())

    def test_refuses_edited_lockfile(self):
        changed = json.loads(self.lock.read_bytes())
        changed["notes"] = "keep this"
        self.lock.write_text(json.dumps(changed, indent=2) + "\n")
        before = self.lock.read_bytes()
        self.assertNotEqual(self.invoke("--remove").returncode, 0)
        self.assertEqual(self.lock.read_bytes(), before)
        self.assertTrue(self.skill.exists())

    def test_refuses_linked_skill(self):
        original = self.project / "original"
        self.skill.rename(original)
        self.skill.symlink_to(original)
        self.assertNotEqual(self.invoke("--remove").returncode, 0)
        self.assertTrue(self.skill.is_symlink())
        self.assertTrue(self.lock.exists())

    def test_removes_only_verified_files(self):
        notes = self.project / ".agents" / "notes.md"
        notes.write_bytes(b"keep")
        result = self.invoke("--remove", "--only", "example")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(notes.read_bytes(), b"keep")
        self.assertFalse(self.skill.parent.parent.exists())
        self.assertFalse(self.lock.exists())


if __name__ == "__main__":
    unittest.main()
