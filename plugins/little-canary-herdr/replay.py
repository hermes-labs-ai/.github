"""Show the released Little Canary demo's recorded outcomes in a Herdr popup."""

import json
import os
import shutil
import subprocess
import sys
from contextlib import suppress
from pathlib import Path
from select import select

VERSIONS = ("0.6.0", "0.5.2")
REQUIREMENT = "Little Canary " + " or ".join(VERSIONS)
BANNERS = {
    f"little-canary {version}".encode() + ending
    for version in VERSIONS
    for ending in (b"", b"\n", b"\r\n")
}
CASE_LABELS = {"clean": "Clean example", "c1-05": "Screened example"}


def run_cli(command, path):
    return subprocess.run(
        command,
        cwd=Path(__file__).resolve().parent,
        env={"PATH": path},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=10,
        check=True,
    ).stdout


def recorded_decisions(output):
    receipt = json.loads(output)
    if (
        not isinstance(receipt, dict)
        or receipt.get("schema") != "little-canary-demo/v1"
        or receipt.get("run_kind") != "REPLAY"
        or receipt.get("command_status") != "REPLAY VERIFIED"
        or type(receipt.get("exit_code")) is not int
        or receipt["exit_code"] != 0
        or receipt.get("degraded") is not False
        or receipt.get("model_call") is not False
        or receipt.get("canary_exercised_this_run") is not False
        or receipt.get("egress") != "none"
    ):
        raise ValueError("Invalid replay status")

    cases = receipt.get("cases")
    if not isinstance(cases, list) or len(cases) != len(CASE_LABELS):
        raise ValueError("Invalid replay cases")

    decisions = {}
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("Invalid replay case")
        case_id, verdict = case.get("id"), case.get("verdict")
        if (
            not isinstance(case_id, str)
            or case_id not in CASE_LABELS
            or case_id in decisions
        ):
            raise ValueError("Invalid replay case ID")
        if verdict not in ("PASS", "BLOCK"):
            raise ValueError("Invalid replay verdict")
        decisions[case_id] = verdict
    return decisions


def show_replay():
    path = os.pathsep.join(
        entry for entry in os.get_exec_path() if os.path.isabs(entry)
    )
    cli = shutil.which("little-canary", path=path)
    if cli is None:
        raise ValueError(f"Install {REQUIREMENT} on the Herdr server's PATH.")

    try:
        version = run_cli([cli, "--version"], path)
    except (OSError, subprocess.SubprocessError) as error:
        raise ValueError(
            "Little Canary version check failed. Check your CLI installation."
        ) from error
    if version not in BANNERS:
        raise ValueError(f"Use {REQUIREMENT} on the Herdr server's PATH.")

    try:
        output = run_cli([cli, "demo", "--replay", "--json"], path)
    except (OSError, subprocess.SubprocessError) as error:
        raise ValueError(
            "Little Canary replay command failed. Check your CLI installation."
        ) from error
    try:
        decisions = recorded_decisions(output)
    except (ValueError, RecursionError) as error:
        raise ValueError("Little Canary returned an invalid replay receipt.") from error

    print("REPLAY VERIFIED")
    print("Recorded screening decisions only. No evaluation of your agent.")
    for case_id, label in CASE_LABELS.items():
        print(f"  {label} ({case_id})  {decisions[case_id]}")


def main():
    status = 0
    try:
        show_replay()
    except ValueError as error:
        print(f"Replay unavailable. {error}")
        status = 2

    if sys.stdin.isatty():
        print("\nPress Enter to close.", flush=True)
        with suppress(KeyboardInterrupt):
            # A terminal line becomes readable on Enter. Leave its content unread.
            select([sys.stdin], [], [])
    return status


if __name__ == "__main__":
    sys.exit(main())
