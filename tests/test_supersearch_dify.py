"""Check offline that the SuperSearch Dify check cannot pass while a source is down."""

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_supersearch_dify as check


def reply(hn="completed", arxiv="completed", status="ok", names=("hn", "arxiv")):
    return {"status": "succeeded", "error": None, "outputs": {
        "status": status,
        "result_count": len(names),
        "sources": [
            {"name": "hn", "status": hn, "result_count": 1},
            {"name": "arxiv", "status": arxiv, "result_count": 1},
        ],
        "results": [{"sources": [name]} for name in names],
    }}


class SuperSearchDifyTests(unittest.TestCase):
    def search(self, *replies):
        answers = iter(replies)
        return check.search(lambda query: next(answers), pause=0)

    def test_results_from_both_sources_pass(self):
        self.assertEqual(self.search(reply())["sources"], {"hn": 1, "arxiv": 1})

    def test_source_down_is_reported_and_never_passes(self):
        down = reply(arxiv="failed", status="partial", names=("hn",))
        recovered = self.search(down, reply())
        self.assertEqual(
            recovered["earlier_attempts_with_a_source_down"], ["arxiv: failed, hn: completed"]
        )
        with self.assertRaises(check.SourceDown):
            self.search(*[down] * check.ATTEMPTS)
        arguments = ["check", "workspace", "--package", "x", "--url", "http://127.0.0.1:1"]
        outcome = ({}, {"published_workflow_on_0.1.1": "arxiv: failed"})
        with (
            patch.object(sys, "argv", arguments),
            patch.object(check, "check_workspace", return_value=outcome),
            patch("builtins.print"),
        ):
            self.assertEqual(check.main(), check.SOURCE_DOWN)

    def test_missing_results_from_a_working_source_fail(self):
        with self.assertRaises(AssertionError):
            self.search(reply(names=("hn",)))

    def test_changed_package_contents_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source"
            source.mkdir()
            (source / "main.py").write_text("one")
            package = Path(folder) / "plugin.difypkg"
            with zipfile.ZipFile(package, "w") as archive:
                archive.writestr("main.py", "one")
            self.assertIn("NOT the reviewed", check.check_package(package, source))
            (source / "main.py").write_text("two")
            with self.assertRaisesRegex(ValueError, "main.py"):
                check.check_package(package, source)


if __name__ == "__main__":
    unittest.main()
