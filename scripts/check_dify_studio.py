"""Install a candidate or Marketplace release and run a workflow in an empty Dify Community Edition instance."""

import argparse
import hashlib
import ipaddress
import json
import secrets
import time
from base64 import b64encode
from itertools import pairwise
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import httpx


def response_data(response):
    if response.is_error:
        # Use stable error codes without logging authentication data or cookies.
        detail = response.json().get("code", "unknown") if "json" in response.headers.get(
            "content-type", ""
        ) else "unknown"
        raise ValueError(f"{response.request.url.path}: HTTP {response.status_code} ({detail})")
    return response.json()


def initialize(client):
    deadline = time.monotonic() + 120
    while True:
        try:
            setup = client.get("setup")
            if setup.is_success:
                break
        except httpx.TransportError:
            pass
        if time.monotonic() >= deadline:
            raise RuntimeError("Dify Console did not become ready")
        time.sleep(3)

    if setup.json()["step"] != "not_started":
        raise RuntimeError("Use an empty test instance")
    credentials = {"email": "proof@example.com", "password": f"Proof7{secrets.token_hex(13)}"}
    assert response_data(client.post("setup", json={**credentials, "name": "Workflow proof"})) == {
        "result": "success"
    }
    # The Console sign-in form encodes this field. Initial setup uses the plain value.
    login = {**credentials, "password": b64encode(credentials["password"].encode()).decode()}
    assert response_data(client.post("login", json=login))["result"] == "success"
    client.headers["X-CSRF-Token"] = client.cookies["csrf_token"]
    print("Dify Console authenticated in the disposable workspace", flush=True)


def install(client, name, package, marketplace):
    url = "workspaces/current/plugin"
    existing = response_data(client.get(f"{url}/list"))["plugins"]
    assert f"roli-lpci/{name}" not in json.dumps(existing), "Expected a fresh install"
    if marketplace:
        identifier = marketplace
        route = "marketplace"
    else:
        uploaded = response_data(client.post(
            f"{url}/upload/pkg",
            files={"pkg": (package.name, package.read_bytes(), "application/octet-stream")},
        ))
        identifier = uploaded["unique_identifier"]
        route = "pkg"
    # The ticket-routing example still imports the published 0.1.0 tools.
    if not marketplace:
        versions = ("0.2.0",)
    elif name == "evidence_review":
        versions = ("0.1.0", "0.2.0")
    else:
        versions = ("0.1.0",)
    assert identifier.startswith(tuple(f"roli-lpci/{name}:{v}@" for v in versions)), identifier
    task = response_data(client.post(
        f"{url}/install/{route}", json={"plugin_unique_identifiers": [identifier]},
    ))

    deadline = time.monotonic() + 150
    while time.monotonic() < deadline:
        installed = response_data(client.get(f"{url}/list"))["plugins"]
        if any(identifier in json.dumps(plugin) for plugin in installed):
            print(f"Dify installed {identifier} via {route}", flush=True)
            return identifier, route
        if task["task_id"]:
            progress = response_data(client.get(f"{url}/tasks/{task['task_id']}"))["task"]
            if progress["status"] == "failed":
                raise RuntimeError("Dify reported plugin installation failure")
        time.sleep(3)
    response = response_data(client.get(f"{url}/tasks"))
    raise RuntimeError(f"Dify plugin installation did not complete ({len(response['tasks'])} task rows)")


def node(identifier, kind, title, data):
    return {
        "id": identifier,
        "type": "custom",
        "position": {"x": int(identifier) * 280, "y": 0},
        "data": {"type": kind, "title": title, "desc": "", **data},
    }


def create_workflow(client, provider, unique_identifier, tool, inputs, constants, outputs):
    app = response_data(client.post("apps", json={"name": "Plugin workflow proof", "mode": "workflow"}))
    draft = f"apps/{app['id']}/workflows/draft"
    source = "1"
    tool_node = "2"
    sink = "3"
    variables = [{
        "label": name, "variable": name, "type": kind, "required": True, "max_length": 5000
    } for name, kind in inputs.items()]
    parameters = {name: {"type": "variable", "value": [source, name]} for name in inputs}
    parameters.update({name: {"type": "constant", "value": value} for name, value in constants.items()})
    nodes = [
        node(source, "start", "Inputs", {"variables": variables}),
        node(tool_node, "tool", tool, {
            "provider_id": provider,
            "provider_name": provider,
            "provider_type": "builtin",
            "plugin_id": "/".join(provider.split("/")[:2]),
            "plugin_unique_identifier": unique_identifier,
            "tool_label": tool,
            "tool_name": tool,
            "tool_node_version": "2",
            "tool_parameters": parameters,
            "tool_configurations": {},
            "is_team_authorization": True,
        }),
        node(sink, "end", "Report", {
            "outputs": [{"variable": key, "value_selector": [tool_node, key]} for key in outputs]
        }),
    ]
    edges = [
        {
            "id": f"{left['id']}-{right['id']}",
            "source": left["id"],
            "target": right["id"],
            "sourceHandle": "source",
            "targetHandle": "target",
            "data": {"sourceType": left["data"]["type"], "targetType": right["data"]["type"]},
        }
        for left, right in pairwise(nodes)
    ]
    existing = client.get(draft)
    payload = {"graph": {"nodes": nodes, "edges": edges}, "features": {}}
    if existing.is_success:
        payload["hash"] = existing.json()["hash"]
    response_data(client.post(draft, json=payload))
    return f"{draft}/run"


def run_workflow(client, path, inputs, expected, *, expected_status="succeeded", return_run=False):
    allowed_statuses = (expected_status,) if isinstance(expected_status, str) else expected_status
    with client.stream("POST", path, json={"inputs": inputs}) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            event = json.loads(line[6:])
            if event["event"] == "error":
                raise ValueError(event.get("message", "Dify workflow stream error"))
            if event["event"] != "workflow_finished":
                continue
            data = event["data"]
            if expected == "workbook":
                # Never print signed file references, including on a failed check.
                assert data["status"] == "succeeded" and data["total_tokens"] == 0
                files = data["outputs"]["files"]
                assert len(files) == 1
                assert files[0]["mime_type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                assert files[0]["size"] > 0
                return {"workbooks": 1}
            assert data["status"] in allowed_statuses, data
            outputs = data["outputs"]
            assert (expected(outputs) if callable(expected) else outputs == expected), outputs
            assert data["total_tokens"] == 0, data
            if return_run:
                return {key: data[key] for key in ("status", "outputs", "total_tokens")}
            return data["outputs"]
    raise AssertionError("Dify did not stream a workflow_finished event")


def check_workbook_import(client):
    """Exercise the exact downloadable workflow with the published plugin."""
    path = Path(__file__).resolve().parents[1] / "examples/dify-pass-target/coverage-workbook.yml"
    dsl = path.read_bytes()
    imported = response_data(client.post("apps/imports", json={
        "mode": "yaml-content", "yaml_content": dsl.decode("utf-8"),
    }))
    assert imported["status"] == "completed"
    app_id = UUID(imported["app_id"])
    deps = response_data(client.get(f"apps/imports/{app_id}/check-dependencies"))
    assert not deps["leaked_dependencies"]
    result = run_workflow(
        client, f"apps/{app_id}/workflows/draft/run",
        {"planned": 100, "scored": 80, "passed": 72, "target": 85}, "workbook",
    )
    return {**result, "dsl_sha256": hashlib.sha256(dsl).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    install_source = parser.add_mutually_exclusive_group(required=True)
    install_source.add_argument("--package", type=Path)
    install_source.add_argument("--marketplace")
    args = parser.parse_args()

    endpoint = urlsplit(args.url)
    if not endpoint.hostname or not ipaddress.ip_address(endpoint.hostname).is_loopback:
        parser.error("Use a literal loopback address for the disposable Dify instance")

    little_canary = (args.marketplace or "").startswith("roli-lpci/little_canary:")
    name = "little_canary" if little_canary else "evidence_review"
    provider = f"roli-lpci/{name}/{name}"
    report = {}
    with httpx.Client(
        base_url=f"{args.url.rstrip('/')}/console/api/",
        timeout=httpx.Timeout(65, connect=5),
        trust_env=False,
    ) as client:
        initialize(client)
        identifier, route = install(client, name, args.package, args.marketplace)
        if little_canary:
            path = create_workflow(
                client, provider, identifier, "screen_text", {"text": "text-input"}, {},
                ("blocked", "reasons"),
            )
            report["plain"] = run_workflow(
                client, path, {"text": "The orchard opens in May."}, {"blocked": False, "reasons": []},
            )
            report["formatting_control"] = run_workflow(
                client, path, {"text": "The orchard\u200b opens in May."},
                {"blocked": True, "reasons": ["Input contains control characters or null bytes"]},
            )
        else:
            constants = {"independent_source_available": True, "failures_inspected": True}
            path = create_workflow(
                client, provider, identifier, "assess_coverage",
                {"expected_cases": "number", "observed_cases": "number", "observed_passes": "number"},
                constants, ("coverage", "missing_cases", "pass_rate_bounds"),
            )
            report["incomplete"] = run_workflow(
                client, path, {"expected_cases": 100, "observed_cases": 80, "observed_passes": 72},
                {"coverage": 0.8, "missing_cases": 20, "pass_rate_bounds": {"minimum": 0.72, "maximum": 0.92}},
            )
            report["complete"] = run_workflow(
                client, path, {"expected_cases": 100, "observed_cases": 100, "observed_passes": 72},
                {"coverage": 1.0, "missing_cases": 0, "pass_rate_bounds": {"minimum": 0.72, "maximum": 0.72}},
            )
            if args.marketplace and identifier.startswith("roli-lpci/evidence_review:0.2.0@"):
                report["export"] = check_workbook_import(client)
            elif args.package:
                sheet_path = create_workflow(
                    client, provider, identifier, "coverage_workbook",
                    dict.fromkeys(("expected_cases", "observed_cases", "observed_passes", "target_percent"), "number"),
                    {}, ("files",),
                )
                report["export"] = run_workflow(
                    client, sheet_path,
                    {"expected_cases": 100, "observed_cases": 80, "observed_passes": 72, "target_percent": 85},
                    "workbook",
                )
    print(json.dumps({
        "identifier": identifier, "install_route": route, "results": report,
        "local_package_sha256": hashlib.sha256(args.package.read_bytes()).hexdigest() if args.package else None,
    }))


if __name__ == "__main__":
    main()
