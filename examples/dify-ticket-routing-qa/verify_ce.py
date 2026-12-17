"""Import and run the exact ticket routing DSL in a disposable Dify CE instance."""

import argparse
import hashlib
import ipaddress
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import httpx
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from check_dify_studio import initialize, install, response_data, run_workflow


PLUGINS = {
    "little_canary": "roli-lpci/little_canary:0.1.0@60f8dc2d33b2f2f87be3c73f9c8c921ef53897ee72c7cb83cc92c68586657614",
    "evidence_review": "roli-lpci/evidence_review:0.1.0@233b4df8aa450f00c500d996de44f05a2f3c55b6ad3a05fa66e6bb3a38f4fda0",
}
DECISIONS = {
    75: "Unresolved at 75%. At least 1 of the 1 missing results must pass.",
    76: "Target missed at 76%. Even 3 passes would fall short of the 4 required.",
    50: "Target met at 50%. The 2 known passes already reach the 2 required.",
}
REPORT_DETAILS = (
    "\n3 of 4 cases scored. Possible pass rate across all cases (rounded): 50.0000% to 75.0000%.\n"
    "Assumes equally weighted pass/fail cases. Check the case list, failures and missing results "
    "before a release decision."
)
LEGACY_FEATURE_DEFAULTS = {
    "file_upload": {},
    "text_to_speech": {"enabled": False, "voice": "", "language": ""},
    "sensitive_word_avoidance": {"enabled": False},
}


def loopback_origin(value):
    try:
        url = urlsplit(value)
        if (url.scheme in ("http", "https") and ipaddress.ip_address(url.hostname or "").is_loopback
                and url.path in ("", "/") and not (url.query or url.fragment)
                and url.username is None and url.password is None):
            return value.rstrip("/")
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use an HTTP origin with a literal loopback address.")


def import_workflow(client, dsl, *, confirm_legacy=False):
    imported = response_data(client.post("apps/imports", json={
        "mode": "yaml-content", "yaml_content": dsl.decode("utf-8"),
    }))
    initial = {
        key: imported.get(key)
        for key in ("status", "current_dsl_version", "imported_dsl_version")
    }
    if confirm_legacy:
        expected = {
            "status": "pending",
            "current_dsl_version": "0.6.0",
            "imported_dsl_version": "0.7.0",
        }
        if initial != expected or imported.get("app_id") is not None:
            raise RuntimeError(f"Unexpected initial import state for Dify 1.14: {initial}")
        import_id = UUID(imported["id"])
        imported = response_data(client.post(f"apps/imports/{import_id}/confirm"))
        if imported.get("app_mode") != "workflow":
            raise RuntimeError("Dify did not confirm the import as a workflow.")
    if imported.get("status") != "completed":
        raise RuntimeError(f"Dify did not complete the import: {imported.get('status')}, initially {initial}")
    return UUID(imported["app_id"]), initial


def run_acceptance_cases(client, app_id, cases, *, legacy=False):
    deps = response_data(client.get(f"apps/imports/{app_id}/check-dependencies"))
    if deps["leaked_dependencies"]:
        raise RuntimeError("Dify reported missing workflow plugin dependencies.")
    # Older releases may count an iteration's absorbed case error differently.
    # The decision, failed/unscored IDs and zero-token check still bind each run.
    statuses = ("succeeded", "partial-succeeded") if legacy else "partial-succeeded"
    runs = {}
    for target, headline in DECISIONS.items():
        expected = {"decision": headline + REPORT_DETAILS, "failed_cases": [3], "unscored_cases": [4]}
        runs[target] = run_workflow(
            client, f"apps/{app_id}/workflows/draft/run",
            {"cases_json": cases.decode("utf-8"), "target": target}, expected,
            expected_status=statuses, return_run=True,
        )
    return runs


def export_legacy_workflow(client, app_id, original):
    result = response_data(client.get(f"apps/{app_id}/export", params={"include_secret": "false"}))
    content = result["data"].encode("utf-8")
    exported = yaml.safe_load(content)
    source = yaml.safe_load(original)
    if exported.get("version") != "0.6.0" or exported.get("kind") != "app":
        raise RuntimeError("Dify did not produce a native DSL 0.6.0 app export.")
    if exported["app"]["mode"] != "workflow":
        raise RuntimeError("Dify changed the app mode during export.")
    for key in ("graph", "environment_variables", "conversation_variables"):
        if exported["workflow"][key] != source["workflow"][key]:
            raise RuntimeError(f"Dify changed workflow {key} during export.")
    expected_features = LEGACY_FEATURE_DEFAULTS | source["workflow"]["features"]
    if exported["workflow"]["features"] != expected_features:
        raise RuntimeError("Dify changed features beyond its documented disabled defaults during export.")
    dependencies = {
        entry["value"]["marketplace_plugin_unique_identifier"]
        for entry in exported["dependencies"]
        if entry["type"] == "marketplace"
    }
    if dependencies != set(PLUGINS.values()) or len(exported["dependencies"]) != len(PLUGINS):
        raise RuntimeError("The native export did not preserve both exact Marketplace dependencies.")
    return content


def verify_coverage_error(client, native):
    control = yaml.safe_load(native)
    coverage, = [node for node in control["workflow"]["graph"]["nodes"] if node["id"] == "coverage"]
    coverage["data"]["tool_parameters"]["expected_cases"] = {"type": "constant", "value": 0}
    app_id, _ = import_workflow(client, yaml.safe_dump(control).encode("utf-8"))

    def blocked_only(outputs):
        return (set(outputs) == {"assessment_error"}
                and isinstance(outputs["assessment_error"], str)
                and bool(outputs["assessment_error"].strip()))

    sample = [{"text": "Please route this routine request.", "expected": "continue"}]
    run = run_workflow(
        client, f"apps/{app_id}/workflows/draft/run",
        {"cases_json": json.dumps(sample), "target": 50}, blocked_only,
        expected_status=("succeeded", "partial-succeeded"), return_run=True,
    )
    return {"status": run["status"], "output_keys": sorted(run["outputs"]),
            "total_tokens": run["total_tokens"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", type=loopback_origin, required=True)
    parser.add_argument("--confirm-legacy-import", action="store_true",
                        help="Exercise the Dify 1.14 DSL warning and native export in this test instance.")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization to enable the acceptance assertions.")

    example = Path(__file__).resolve().parent
    dsl = (example / "ticket-routing-qa.yml").read_bytes()
    cases = (example / "cases.json").read_bytes()
    round_trip = None
    with httpx.Client(base_url=f"{args.url}/console/api/", timeout=httpx.Timeout(65, connect=5),
                      trust_env=False) as client:
        initialize(client)
        for name, identifier in PLUGINS.items():
            install(client, name, package=None, marketplace=identifier)

        app_id, initial = import_workflow(client, dsl, confirm_legacy=args.confirm_legacy_import)
        runs = run_acceptance_cases(client, app_id, cases, legacy=args.confirm_legacy_import)
        if args.confirm_legacy_import:
            print(json.dumps({"confirmed_import": initial, "runs": runs}), flush=True)
            native = export_legacy_workflow(client, app_id, dsl)
            native_id, native_import = import_workflow(client, native)
            native_runs = run_acceptance_cases(client, native_id, cases, legacy=True)
            if native_id == app_id or native_runs != runs:
                raise RuntimeError("The reimported native DSL did not reproduce the confirmed workflow.")
            round_trip = {"dsl_sha256": hashlib.sha256(native).hexdigest(), "import": native_import,
                          "runs": native_runs, "coverage_error_control": verify_coverage_error(client, native)}

    print(json.dumps({
        "dsl_sha256": hashlib.sha256(dsl).hexdigest(),
        "cases_sha256": hashlib.sha256(cases).hexdigest(),
        "plugins": PLUGINS,
        "initial_import": initial,
        "runs": runs,
        "native_round_trip": round_trip,
    }))


if __name__ == "__main__":
    main()
