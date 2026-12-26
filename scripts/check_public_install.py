"""Check a public default install independently of the developer's host profile."""

import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.request

REPO = "https://github.com/hermes-labs-ai/.github"
CLIENTS = {
    "gemini": (
        "@google/gemini-cli/-/gemini-cli-0.72.0.tgz",
        "xPmxRGr5Aur4/Kru8qdLNYxpXgc68UcHeQiu4Kt96HqH+5SMU32ND66tZCtgTkYeCC2uKrGP6MzIepOk/yl5ww==",
        "bundle/gemini.js",
    ),
    "qwen": (
        "@qwen-code/qwen-code/-/qwen-code-0.29.9.tgz",
        "uiw85CpO/KEgqxVr6iHWG0fTovjkYkwTtV4pHyM2emFipobw5JZxxVNT1LpMWiEYTfrT0FCMkjSsODtx/7fZ1g==",
        "cli-entry.js",
    ),
}
# These remote-only extensions need no local commands, hooks, policies or context.
COMMON_CONTENT = ("hooks", "commands", "skills", "agents", "policies")
CLIENT_CONTENT = {
    "gemini": ("GEMINI.md",),
    "qwen": ("QWEN.md", "AGENTS.md", "workflows", "plugin.json"),
}


def connected(output: str) -> bool:
    status = re.compile(
        r"✓ evidence-review(?: \(from hermes-evidence-review\))?: "
        r"https://hermes-labs\.ai/api/mcp \(http\) - Connected"
    )
    return any(status.fullmatch(line.strip()) for line in output.splitlines())


def check_content(client: str, published: Path, root: Path) -> str:
    """Require the reviewed manifest and nothing else the client loads. Return the installed source.

    Both clients install the latest GitHub release if there is one, so unrelated files can differ from main.
    """
    record = json.loads((root / f".{client}-extension-install.json").read_text())
    if record["type"] == "github-release" and record.get("releaseTag"):
        source = f"github-release {record['releaseTag']}"
    elif record["type"] == "git":
        source = "git"
    else:
        raise ValueError(f"Unexpected {client} install source or missing release tag")
    manifest = f"{client}-extension.json"
    installed = root / manifest
    if not installed.is_file() or installed.read_bytes() != (published / manifest).read_bytes():
        raise ValueError(f"{manifest} installed from {source} differs from public main")
    for path in COMMON_CONTENT + CLIENT_CONTENT[client]:
        if (root / path).exists():
            raise ValueError(f"Unexpected {path} installed from {source}")
    return source


def verify(client: str, published: Path, home: Path) -> None:
    package, integrity, entry = CLIENTS[client]
    with urllib.request.urlopen("https://registry.npmjs.org/" + package, timeout=30) as reply:
        archive = reply.read()
    if hashlib.sha512(archive).digest() != base64.b64decode(integrity):
        raise ValueError("Unexpected CLI archive digest")
    subprocess.run(["tar", "-xzf", "-"], cwd=home, input=archive, check=True)
    work = home / "project"
    work.mkdir()

    def run(*args):
        result = subprocess.run(
            ["node", str(home / "package" / entry), *args],
            cwd=work, timeout=90, check=True, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # Gemini writes its MCP listing to stderr.
            env={"HOME": str(home), "PATH": os.environ["PATH"], "NO_COLOR": "1", "CI": "true"},
        )
        return re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)

    manifest = json.loads((published / f"{client}-extension.json").read_text())
    if manifest["name"] != "hermes-evidence-review":
        raise ValueError("Unexpected extension name")
    print(client, run("--version").strip(), flush=True)
    run("extensions", "install", REPO, "--consent")
    root = home / f".{client}" / "extensions" / manifest["name"]
    source = check_content(client, published, root)
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=published, text=True)
    print(f"Manifest {manifest['version']} from {source} matches main at {rev.strip()}", flush=True)
    servers = run("mcp", "list")
    print(servers)
    if not connected(servers):
        raise ValueError("Expected a connected Evidence Review server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="Evidence Review ") as folder:
        verify(sys.argv[1], Path(sys.argv[2]).resolve(), Path(folder))
