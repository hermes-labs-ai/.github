"""Run five public or synthetic examples in an isolated temporary directory."""
import hashlib
import json
import os
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from jsonschema import Draft202012Validator

RAW = "https://raw.githubusercontent.com/hermes-labs-ai/"
LINT = "lintlang/8c624b1cc71d99b57efc92148ac8d3e05209e45c/samples/"
JUNIT = "hermes-rubric/eefee5413d2c6749763c5f70ba7848e5ee30db70/examples/junit/"
SCHEMA = "supersearch/a6c65932deea1df4345a98c9c87a22d76de312d9/docs/search-receipt-v1.schema.json"
FILES = {
    "bad_tool_descriptions.yaml": (LINT, "a9ba95c02f43ab35662db424e3b524fc10a3c0bbb5489e8375be653891fe7e7f"),
    "clean_config.yaml": (LINT, "2b3e58a64d01e614329026ca21ad41105058e82c769ec174c62c341bd1466e27"),
    "export_junit.py": (JUNIT, "15f386c79609fae5abc0a92f3d238cabc1ec061432869c82ffc12414fa0d81fd"),
    "fixtures/complete.json": (JUNIT, "fb05ecf6b8bed7c7e3f2348357502d0a4753ed402bdb8cff513f1edb32ecd690"),
    "fixtures/below.json": (JUNIT, "7f56231b8798328950544f72eec9e3ea12076e6c32647f1e2683d9a418167e12"),
    "fixtures/partial.json": (JUNIT, "2271d6b130e71515b32046f87d5765209f56e898b1dfdf3721403fc1a98b362e"),
    "fixtures/citation-gap.json": (JUNIT, "c49f70e90d571d61b3a9a916785492e154bcd5b3dbcd504ed915346445b57402"),
    "fixtures/malformed.json": (JUNIT, "2cdb9629c0201404ae2c944dc7ffe7b794b845b63d9ae7ab3a17feffe23f77bd"),
    "schema.json": (SCHEMA, "ec1bd85e669f59d832cea617510179a9e4ea03458b543e01f23239b789715742"),
}


def main():
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as folder:
        root = Path(folder)
        (root / "fixtures").mkdir()
        (root / "tmp").mkdir()
        env = {
            "HOME": folder, "TMPDIR": str(root / "tmp"), "PATH": os.environ["PATH"],
            "UV_CACHE_DIR": str(root / "cache"), "UV_NO_CONFIG": "1",
        }

        def run(command, expected=0):
            result = subprocess.run(command, cwd=root, env=env, stdout=subprocess.PIPE,
                                    timeout=120)
            if result.returncode != expected:
                raise SystemExit(f"{command[0]} exited {result.returncode}, expected {expected}")
            return result.stdout

        for file, (source, digest) in FILES.items():
            url = RAW + (source if file == "schema.json" else source + file)
            data = run(["curl", "-q", "-fsS", "--max-time", "20", url])
            if hashlib.sha256(data).hexdigest() != digest:
                raise SystemExit(f"Unexpected bytes for {file}")
            (root / file).write_bytes(data)

        scan = ["uvx", "--from", "lintlang==0.9.0", "lintlang", "scan", "--format", "json",
                "--fail-on", "review", "--"]
        bad, = json.loads(run(scan + ["./bad_tool_descriptions.yaml"], 1))
        clean, = json.loads(run(scan + ["./clean_config.yaml"]))
        if (bad["verdict"], clean["verdict"]) != ("FAIL", "PASS"):
            raise SystemExit("Unexpected LintLang verdicts")
        print("LintLang: FAIL (exit 1), PASS (exit 0)")

        replay = run(["uvx", "--isolated", "--from", "little-canary==0.5.1",
                      "little-canary", "demo", "--replay"]).decode()
        lines = {" ".join(line.split()) for line in replay.splitlines()}
        if not {"VERDICT PASS", "VERDICT BLOCK", "REPLAY VERIFIED"} <= lines:
            raise SystemExit("Unexpected Little Canary replay")
        print("Little Canary: PASS, BLOCK, REPLAY VERIFIED")

        anchor = run(["uvx", "--from", "hermes-blind==0.4.0", "hermes-blind", "demo"])
        if b"anchor-extracted from turn 1" not in anchor or b"synthetic-demo.jsonl" not in anchor:
            raise SystemExit("Unexpected Hermes Blind demo")
        print("Hermes Blind: synthetic anchor extracted from turn 1")

        cases = ("complete", "below", "partial", "citation-gap", "unavailable", "malformed")
        command = ["python3", "-I", "export_junit.py", "--minimum-score", "8", "--output", "junit.xml"]
        run(command + [f"{name}=fixtures/{name}.json" for name in cases], 2)
        tests = ElementTree.parse(root / "junit.xml").findall(".//testcase")
        counts = Counter(next((item.tag for item in case if item.tag != "system-out"), "pass")
                         for case in tests)
        if counts != {"pass": 1, "failure": 1, "skipped": 2, "error": 2}:
            raise SystemExit("Unexpected JUnit outcomes")
        print("Hermes Rubric: 1 pass, 1 failure, 2 skipped, 2 errors (exit 2)")

        receipt = json.loads(run(["uvx", "--from", "hermes-supersearch==0.13.0", "supersearch",
                                  "search", "evaluation of language models", "--sources", "arxiv",
                                  "--max-per-source", "2", "--deadline", "12"]))
        schema = json.loads((root / "schema.json").read_bytes())
        Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER).validate(receipt)
        if receipt["status"] != "ok" or len(receipt["results"]) != receipt["result_count"]:
            raise SystemExit("Incomplete search or inconsistent result count")
        print(f"SuperSearch: schema valid, {receipt['result_count']} results from arXiv")


if __name__ == "__main__":
    main()
