"""Inspect a fixed Hermes Rubric JUnit report in a Herdr popup."""

import sys
from contextlib import suppress
from hashlib import sha256
from pathlib import Path
from select import select
from xml.etree import ElementTree

REPORT = Path(__file__).with_name("assessment.xml")
REPORT_SHA256 = "77ce3a0b827f478a7b35736c12bc0af5e4d1f4544237b6089eab9d19058f9745"


def show_replay():
    data = REPORT.read_bytes()
    if sha256(data).hexdigest() != REPORT_SHA256:
        raise ValueError("Report checksum mismatch")

    report = ElementTree.fromstring(data)
    counts = report.attrib
    skipped = int(counts["skipped"])
    failures = int(counts["failures"])
    passed = int(counts["tests"]) - skipped - failures - int(counts["errors"])
    candidate, fallback = report.findall("./testsuite/testcase")
    hold_reason = fallback.find("skipped").attrib["message"]

    print(f"{passed} passed  |  {skipped} skipped  |  {failures} failures")
    print()
    print(f"PASS  {candidate.attrib['name']}")
    print(f"HOLD  {fallback.attrib['name']} (JUnit skip)")
    print(f"      {hold_reason}")
    print()
    print("Saved exit codes")
    print("  Hermes Rubric v1.3.2 producer   1  Policy held")
    print("  JUnit Report Action v6.7.1      0  Report succeeded")
    print()
    print("The workflow job running the producer gates CI.")


def main():
    status = 0
    try:
        show_replay()
    except (OSError, ValueError):
        print("Replay unavailable. The bundled report is missing or has changed.")
        status = 2

    if sys.stdin.isatty():
        print("\nPress Enter to close.", flush=True)
        with suppress(KeyboardInterrupt):
            # Enter makes the terminal line readable without consuming its contents.
            select([sys.stdin], [], [])
    return status


if __name__ == "__main__":
    sys.exit(main())
