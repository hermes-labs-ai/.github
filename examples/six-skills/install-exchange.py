"""Install selected Exchange skills into a new Codex project and verify the exact files."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SOURCE = "agentskillexchange/skills"
PIN = "skills@1.5.7"


def verify(project, records):
    root = project / ".agents" / "skills"
    lockfile = project / "skills-lock.json"
    if any(path.is_symlink() for path in (project, root.parent, root, lockfile)):
        raise ValueError("Refusing a linked project, skills directory or lockfile")
    names = {row["manifest"] for row in records}
    directories = {name.lower().replace(" ", "-") for name in names}
    if {p.name for p in root.iterdir()} != directories:
        raise ValueError("Unexpected set of installed skills")
    expected = {}
    for row in sorted(records, key=lambda row: row["manifest"]):
        name = row["manifest"]
        expected[name] = {
            "source": SOURCE,
            "sourceType": "github",
            "skillPath": f"skills/{row['slug']}/SKILL.md",
            "computedHash": row["computed_hash"],
        }
        directory = root / name.lower().replace(" ", "-")
        if directory.is_symlink():
            raise ValueError(f"Unexpected linked directory in {name}")
        files = list(directory.iterdir())
        if any(path.is_symlink() or not path.is_file() for path in files):
            raise ValueError(f"Unexpected symlink or directory in {name}")
        actual = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
        if actual != row["file_sha256"]:
            raise ValueError(f"Catalog changed for {name}. Review new bytes before use.")
    lock = json.dumps({"version": 1, "skills": expected}, indent=2) + "\n"
    if lockfile.read_bytes() != lock.encode("utf-8"):
        raise ValueError("Unexpected or modified skills-lock.json")


def remove(project, records):
    verify(project, records)
    root = project / ".agents" / "skills"
    for row in records:
        directory = root / row["manifest"].lower().replace(" ", "-")
        for filename in row["file_sha256"]:
            (directory / filename).unlink()
        directory.rmdir()
    root.rmdir()
    if not any(root.parent.iterdir()):
        root.parent.rmdir()
    (project / "skills-lock.json").unlink()
    print(f"Removed {len(records)} verified skills from {project}")


def check_codex(project, env, names):
    codex = shutil.which("codex")
    if not codex or not Path("/usr/bin/sandbox-exec").is_file():
        raise ValueError("The optional discovery check requires Codex CLI and macOS sandbox-exec")
    command = [
        "/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)",
        codex, "debug", "prompt-input",
    ]
    result = subprocess.run(command, env=env, cwd=project, check=True,
                            stdout=subprocess.PIPE, text=True, timeout=30)
    messages = json.loads(result.stdout)
    metadata = "\n".join(
        item["text"] for message in messages if message.get("role") == "developer"
        for item in message.get("content", []) if item.get("type") == "input_text"
    )
    aliases = dict(re.findall(r"^- `(r\d+)` = `([^\n]+)`$", metadata, re.MULTILINE))
    root = project.resolve() / ".agents" / "skills"
    for name in names:
        path = root / name.lower().replace(" ", "-") / "SKILL.md"
        paths = [str(path)] + [
            f"{key}/{path.relative_to(root)}" for key, value in aliases.items()
            if Path(value) == root
        ]
        if not any(f"- {name}: (file: {file})" in metadata.splitlines() for file in paths):
            raise ValueError(f"Codex did not list {name}")
    print(f"Offline Codex discovery confirmed for {len(names)} skills")


def main():
    records = json.loads(Path(__file__).with_name("exchange.json").read_text(encoding="utf-8"))["results"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new project directory or installed project with --remove")
    parser.add_argument("--only", choices=[r["slug"] for r in records], help="install one skill")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-codex", action="store_true", help="confirm discovery on macOS")
    mode.add_argument("--remove", action="store_true", help="remove the verified installation only")
    args = parser.parse_args()
    if args.only:
        records = [r for r in records if r["slug"] == args.only]
    target = args.destination.absolute()
    if args.remove:
        remove(target, records)
        return
    if target.exists() or target.is_symlink():
        parser.error("Choose a new project directory")
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        scratch = Path(folder)
        project = scratch / "project"
        project.mkdir()
        home = scratch / "home"
        home.mkdir()
        temporary = scratch / "tmp"
        temporary.mkdir()
        env = {
            "PATH": os.environ["PATH"], "HOME": str(home), "TMPDIR": str(temporary),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0", "DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1",
            "CI": "1", "npm_config_registry": "https://registry.npmjs.org",
            "npm_config_ignore_scripts": "true", "npm_config_audit": "false",
            "npm_config_fund": "false", "npm_config_update_notifier": "false",
        }
        command = [
            "npm", "exec", "--yes", f"--package={PIN}", "--", "skills", "add", SOURCE,
            "--skill", *(row["manifest"] for row in records), "--agent", "codex", "--copy", "--yes",
        ]
        subprocess.run(command, env=env, cwd=project, check=True, timeout=150)
        verify(project, records)
        if args.check_codex:
            check_codex(project, env, {row["manifest"] for row in records})
        target.mkdir()
        try:
            (project / "skills-lock.json").rename(target / "skills-lock.json")
            (project / ".agents").rename(target / ".agents")
        except OSError:
            (target / "skills-lock.json").unlink(missing_ok=True)
            target.rmdir()
            raise
    count = sum(len(row["file_sha256"]) for row in records)
    print(f"Verified {count} files across {len(records)} skills in {target}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Stopped: {error}") from error
