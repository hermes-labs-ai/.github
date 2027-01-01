"""Check the SuperSearch 0.1.1 package, then update to it and run it in an empty Dify Community Edition instance.

Exit codes: 0 every check passed, 1 a check failed, 75 a public source was down so the result is open.
"""

import argparse
import hashlib
import ipaddress
import json
import os
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

PACKAGE_SHA256 = "2168d77f2a2880e32b50881c9ace880316c33e73794418a341f63b0b1499fb3b"
PLUGIN = "roli-lpci/supersearch"
PROVIDER = f"{PLUGIN}/supersearch"
OLD = f"{PLUGIN}:0.1.0@8123e5e9a0db4199e4b7a4f47f6a0b61a62865a82ede595e673fb3b91b7d6054"
NEW = f"{PLUGIN}:0.1.1@"
INPUT_ERROR = "Provide public search terms between 1 and 200 characters."
SOURCES = {"hn", "arxiv"}
SOURCE_DOWN = 75
ATTEMPTS = 3


class SourceDown(Exception):
    """A public source did not complete its search."""


def check_package(package, source):
    """Compare the unsigned package with the reviewed hash, or file by file when the hash differs."""
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    if digest == PACKAGE_SHA256:
        return f"The package built here has the reviewed SHA-256 {digest}."
    with zipfile.ZipFile(package) as archive:
        packed = {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}
    files = {
        path.relative_to(source).as_posix(): path.read_bytes() for path in source.rglob("*") if path.is_file()
    }
    different = sorted(name for name in packed.keys() | files.keys() if packed.get(name) != files.get(name))
    if different:
        raise ValueError(f"Package SHA-256 is {digest}, not {PACKAGE_SHA256}. Different files: {different}")
    return (
        f"The package built here has SHA-256 {digest}, NOT the reviewed {PACKAGE_SHA256}. "
        f"All {len(files)} files inside are identical to the source commit."
    )


def check_search(outputs):
    """Accept results from both sources. Raise SourceDown when a source did not complete."""
    statuses = {source["name"]: source["status"] for source in outputs["sources"]}
    assert statuses.keys() == SOURCES, statuses
    if set(statuses.values()) != {"completed"}:
        raise SourceDown(", ".join(f"{name}: {status}" for name, status in sorted(statuses.items())))
    assert outputs["status"] == "ok", outputs["status"]
    assert outputs["result_count"] == len(outputs["results"])
    found = {name for result in outputs["results"] for name in result["sources"]}
    assert found == SOURCES, f"Results came only from {sorted(found)}"
    return {
        "status": outputs["status"],
        "result_count": outputs["result_count"],
        "sources": {source["name"]: source["result_count"] for source in outputs["sources"]},
    }


def search(run, pause=20):
    """Run a live search. Try again only when a source is down."""
    down = []
    for attempt in range(ATTEMPTS):
        # arXiv asks for at least three seconds between requests.
        time.sleep(pause if attempt else min(pause, 3))
        data = run("transformer")
        assert data["status"] == "succeeded", data["error"]
        try:
            result = check_search(data["outputs"])
        except SourceDown as error:
            down.append(str(error))
            print(f"Source down on attempt {attempt + 1}: {error}", flush=True)
        else:
            return {**result, "earlier_attempts_with_a_source_down": down}
    raise SourceDown("; ".join(down))


def check_blank(run):
    data = run("   ")
    assert data["status"] == "failed", data["status"]
    assert INPUT_ERROR in data["error"], data["error"]
    return INPUT_ERROR


def check_workspace(url, package):
    import httpx
    from check_dify_studio import create_workflow, initialize, install, response_data

    plugins = "workspaces/current/plugin"
    timeout = httpx.Timeout(65, connect=5)
    report, down = {}, {}
    with (
        httpx.Client(base_url=f"{url}/console/api/", timeout=timeout, trust_env=False) as client,
        httpx.Client(base_url=f"{url}/v1/", timeout=timeout, trust_env=False) as api,
    ):

        def wait_for(ready, what, task=None):
            deadline = time.monotonic() + 150
            while time.monotonic() < deadline:
                rows = response_data(client.get(f"{plugins}/list"))["plugins"]
                rows = [row for row in rows if row["plugin_id"] == PLUGIN]
                if ready(rows):
                    return rows
                if task:
                    state = response_data(client.get(f"{plugins}/tasks/{task}"))["task"]
                    if state["status"] == "failed":
                        raise RuntimeError(f"Dify reported a failure: {what}")
                time.sleep(2)
            raise RuntimeError(f"Dify did not finish in time: {what}")

        def run(query):
            """Call the published workflow through Dify's public API, as an app would."""
            return response_data(api.post(
                "workflows/run", json={"inputs": {"query": query}, "response_mode": "blocking", "user": "proof"},
            ))["data"]

        def live(name):
            try:
                report[name] = search(run)
            except SourceDown as error:
                down[name] = str(error)

        initialize(client)
        old, _ = install(client, "supersearch", None, OLD)
        draft = create_workflow(
            client, PROVIDER, old, "search_public", {"query": "text-input"}, {},
            ("status", "result_count", "sources", "results"),
        )
        app = draft.removesuffix("/workflows/draft/run")
        response_data(client.post(f"{app}/workflows/publish", json={}))
        # The key opens only this disposable app and is never printed.
        key = response_data(client.post(f"{app}/api-keys"))["token"]
        api.headers["Authorization"] = f"Bearer {key}"
        report["blank_query_on_0.1.0"] = check_blank(run)

        new = response_data(client.post(
            f"{plugins}/upload/pkg", files={"pkg": (package.name, package.read_bytes(), "application/octet-stream")},
        ))["unique_identifier"]
        assert new.startswith(NEW), new
        # 0.1.1 is not on the Marketplace yet. This route starts the same daemon upgrade as the Marketplace
        # route, with the uploaded package and without contacting GitHub. The last three fields are only labels.
        task = response_data(client.post(f"{plugins}/upgrade/github", json={
            "original_plugin_unique_identifier": old,
            "new_plugin_unique_identifier": new,
            "repo": "hermes-labs-ai/supersearch",
            "version": "0.1.1",
            "package": package.name,
        }))
        rows = wait_for(
            lambda rows: [row["plugin_unique_identifier"] for row in rows] == [new],
            "update from 0.1.0 to 0.1.1", task["task_id"],
        )
        report["updated"] = {"from": old, "to": new}
        print(f"Dify updated {old} to {new}", flush=True)
        report["blank_query_on_0.1.1"] = check_blank(run)
        live("published_workflow_on_0.1.1")

        # Dify gives a debugged plugin the same name as an installed one. Remove the installed one first,
        # so that only the debugging connection can answer.
        response_data(client.post(
            f"{plugins}/uninstall", json={"plugin_installation_id": rows[0]["installation_id"]},
        ))
        wait_for(lambda rows: not rows, "removal of the installed plugin")
        debug = response_data(client.get(f"{plugins}/debugging-key"))
        assert debug["host"] in {"localhost", "127.0.0.1"}, debug["host"]
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryFile("w+") as log:
            with zipfile.ZipFile(package) as archive:
                archive.extractall(folder)
            process = subprocess.Popen(
                [sys.executable, "-B", "-m", "main"], cwd=folder, stdout=log, stderr=subprocess.STDOUT,
                env={
                    "PATH": os.environ["PATH"],
                    "INSTALL_METHOD": "remote",
                    "REMOTE_INSTALL_HOST": debug["host"],
                    "REMOTE_INSTALL_PORT": str(debug["port"]),
                    "REMOTE_INSTALL_KEY": debug["key"],
                },
            )
            try:
                wait_for(
                    lambda rows: [(row["version"], row["source"]) for row in rows] == [("0.1.1", "remote")],
                    "remote debugging connection",
                )
                print("The plugin is connected by remote debugging", flush=True)
                live("remote_debugging_on_0.1.1")
                assert process.poll() is None, "The debugged plugin stopped"
            except Exception:
                log.seek(0)
                print(log.read()[-4000:].replace(debug["key"], "[debugging key]"), flush=True)
                raise
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    return report, down


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    built = commands.add_parser("package", help="check the unsigned package")
    built.add_argument("--package", type=Path, required=True)
    built.add_argument("--source", type=Path, required=True)
    workspace = commands.add_parser("workspace", help="use the signed package in a workspace")
    workspace.add_argument("--package", type=Path, required=True)
    workspace.add_argument("--url", required=True)
    args = parser.parse_args()

    if args.command == "package":
        print(check_package(args.package, args.source))
        return 0
    endpoint = urlsplit(args.url)
    if not endpoint.hostname or not ipaddress.ip_address(endpoint.hostname).is_loopback:
        parser.error("Use a literal loopback address for the disposable Dify instance")
    report, down = check_workspace(args.url.rstrip("/"), args.package)
    result = "OPEN: a source was down, this is not a pass" if down else "PASSED"
    print(json.dumps({"result": result, "checks": report, "source_down": down}, indent=2))
    if down:
        print(f"::error title=A source was down::{json.dumps(down)} This run does not prove the live search.")
        return SOURCE_DOWN
    return 0


if __name__ == "__main__":
    sys.exit(main())
