"""Run the repository flow in a disposable Activepieces CE 0.94.0 Studio instance."""

import copy
import hashlib
import json
import secrets
import time
from pathlib import Path
from queue import Empty, Queue

import requests
import socketio

ORIGIN = "http://127.0.0.1:18080"
EXAMPLE = (
    Path(__file__).resolve().parents[1]
    / "examples/evidence-review-activepieces/incident-handoff.json"
)
DEFAULT = {
    "status": "details_needed",
    "tasks": [
        {"owner": "Incident lead", "task": "Describe what actually happened."},
        {
            "owner": "Record owner",
            "task": "Find a reproduction or the nearest failing trace, log, or session record.",
        },
    ],
}


def request(client, path, body=None):
    response = client.request(
        "GET" if body is None else "POST",
        ORIGIN + "/api/v1/" + path,
        json=body,
        timeout=45,
        allow_redirects=False,
    )
    if not 200 <= response.status_code < 300:
        # Response bodies, headers and exception text can contain credentials.
        raise SystemExit(
            f"Activepieces {path.split('/')[0]} returned HTTP {response.status_code}"
        )
    return response.json()


def import_example(client, project_id, template):
    # The health endpoint becomes available before the piece catalog finishes syncing.
    print("Waiting for the exact manual trigger in the Studio catalog", flush=True)
    endpoint = ORIGIN + "/api/v1/pieces/@activepieces/piece-manual-trigger"
    for _ in range(90):
        response = client.get(
            endpoint,
            params={"version": "0.0.13", "projectId": project_id},
            allow_redirects=False,
            timeout=10,
        )
        if response.status_code == 200:
            if "manual_trigger" not in response.json()["triggers"]:
                raise SystemExit("Manual trigger missing from piece metadata")
            break
        if response.status_code != 404:
            raise SystemExit(f"Piece metadata returned HTTP {response.status_code}")
        time.sleep(2)
    else:
        raise SystemExit("Manual trigger 0.0.13 unavailable after catalog sync wait")
    print("Creating a new disabled flow", flush=True)
    flow = request(
        client,
        "flows",
        {"projectId": project_id, "displayName": template["displayName"]},
    )
    print("Importing the repository flow using Studio IMPORT_FLOW", flush=True)
    path = "flows/" + flow["id"]
    request(
        client,
        path,
        {
            "type": "IMPORT_FLOW",
            "request": {
                key: template[key]
                for key in ("displayName", "trigger", "schemaVersion", "notes")
            },
        },
    )
    saved = request(client, path)
    if saved["projectId"] != project_id or saved["status"] != "DISABLED":
        raise SystemExit("Expected a disabled flow in the disposable project")
    version = saved["version"]
    step = version["trigger"]
    for name in ("trigger", "step_1", "step_2", "step_3"):
        if not step or step["name"] != name or step.get("skip"):
            raise SystemExit(f"Import lost or disabled {name}")
        step = step.get("nextAction")
    if step:
        raise SystemExit("Imported flow contained an unexpected step")
    return saved


def run_example(client, auth, flow, expected):
    # Studio starts test runs over Socket.IO. GET flow-runs/:id reads the persisted step logs.
    version_id = flow["version"]["id"]
    started = Queue()
    socket = socketio.Client(reconnection=False, http_session=client)
    socket.on("TEST_FLOW_RUN_STARTED", started.put)
    print("Connecting to the Studio test runner", flush=True)
    socket.connect(
        ORIGIN,
        auth=auth,
        transports=["websocket"],
        socketio_path="api/socket.io",
        wait_timeout=15,
    )
    try:
        print("Requesting one TEST_FLOW_RUN", flush=True)
        socket.emit("TEST_FLOW_RUN", {"flowVersionId": version_id})
        try:
            run = started.get(timeout=45)
        except Empty:
            raise SystemExit("Studio did not acknowledge the test run") from None
        if run["flowVersionId"] != version_id:
            raise SystemExit("Studio acknowledged a different flow version")
        print("Checking persisted engine output", flush=True)
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            result = request(client, "flow-runs/" + run["id"])
            if result["status"] not in ("QUEUED", "RUNNING"):
                break
            time.sleep(2)
        else:
            raise SystemExit("Timed out waiting for a terminal run")
    finally:
        socket.disconnect()

    if (
        result["flowVersionId"] != version_id
        or result["flowId"] != flow["id"]
        or result["projectId"] != auth["projectId"]
        or result["environment"] != "TESTING"
    ):
        raise SystemExit("Persisted run did not match the imported draft")
    steps = result.get("steps") or {}
    print("Engine status", result["status"], flush=True)
    for name in ("step_1", "step_2", "step_3"):
        if steps.get(name, {}).get("status") != "SUCCEEDED":
            raise SystemExit(f"Engine did not complete {name} successfully")
    if result["status"] != "SUCCEEDED" or steps["step_3"]["output"] != expected:
        raise SystemExit("Unexpected final status or handoff tasks")


def main():
    data = EXAMPLE.read_bytes()
    print(
        "Activepieces CE example SHA-256", hashlib.sha256(data).hexdigest(), flush=True
    )
    (template,) = json.loads(data)["flows"]
    with requests.Session() as client:
        client.trust_env = False
        flags = request(client, "flags")
        if (
            flags["EDITION"] != "ce"
            or flags["CURRENT_VERSION"] not in ("0.94.0", "0.94.0-hotfix.1")
            or flags.get("USER_CREATED")
        ):
            raise SystemExit(
                "Expected an unused Activepieces CE 0.94.0 instance on loopback"
            )
        print("Creating a disposable Studio user", flush=True)
        user = request(
            client,
            "authentication/sign-up",
            {
                "firstName": "Incident",
                "lastName": "Tester",
                "email": "handoff@example.invalid",
                "password": "Aa1!" + secrets.token_hex(20),
                "trackEvents": False,
                "newsLetter": False,
            },
        )
        if not user.get("projectId"):
            raise SystemExit("First user did not receive a test project")
        auth = {"projectId": user["projectId"], "token": user["token"]}
        client.headers["Authorization"] = "Bearer " + user["token"]
        flow = import_example(client, user["projectId"], template)
        run_example(client, auth, flow, DEFAULT)
        print("PASS default: details_needed, Incident lead and Record owner")
        for evidence, status, owner, task in (
            (
                "restricted",
                "details_needed",
                "Record owner",
                "Prepare a redacted reproduction or failing record that you have permission to share.",
            ),
            (
                "shareable_reproduction",
                "checklist_ready",
                "Incident lead",
                "Check sharing permission and review the draft with the service owner.",
            ),
        ):
            variant = copy.deepcopy(template)
            variant["trigger"]["nextAction"]["settings"]["input"].update(
                observed_behavior_described="yes", evidence=evidence
            )
            flow = import_example(client, user["projectId"], variant)
            expected = {"status": status, "tasks": [{"owner": owner, "task": task}]}
            run_example(client, auth, flow, expected)
            print(f"PASS {evidence}: {status}, {owner}")


if __name__ == "__main__":
    try:
        main()
    except (
        requests.RequestException,
        socketio.exceptions.SocketIOError,
        ValueError,
        LookupError,
        TypeError,
    ) as error:
        raise SystemExit(
            f"Activepieces check stopped ({type(error).__name__})"
        ) from None
