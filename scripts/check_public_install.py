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


def connected(output: str) -> bool:
    status = re.compile(
        r"✓ evidence-review(?: \(from hermes-evidence-review\))?: "
        r"https://hermes-labs\.ai/api/mcp \(http\) - Connected"
    )
    return any(status.fullmatch(line.strip()) for line in output.splitlines())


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
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=published)
    files = tracked.decode().rstrip("\0").split("\0")
    for path in files:
        if (published / path).read_bytes() != (root / path).read_bytes():
            raise ValueError(f"Installed file differs from public main: {path}")
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=published, text=True)
    print(f"Matched {len(files)} files at {rev.strip()} for {manifest['version']}", flush=True)
    servers = run("mcp", "list")
    print(servers)
    if not connected(servers):
        raise ValueError("Expected a connected Evidence Review server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="Evidence Review ") as folder:
        verify(sys.argv[1], Path(sys.argv[2]).resolve(), Path(folder))
