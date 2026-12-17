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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", type=loopback_origin, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimization to enable the acceptance assertions.")

    example = Path(__file__).resolve().parent
    dsl = (example / "ticket-routing-qa.yml").read_bytes()
    cases = (example / "cases.json").read_bytes()
    runs = {}
    with httpx.Client(base_url=f"{args.url}/console/api/", timeout=httpx.Timeout(65, connect=5),
                      trust_env=False) as client:
        initialize(client)
        for name, identifier in PLUGINS.items():
            install(client, name, package=None, marketplace=identifier)

        imported = response_data(client.post("apps/imports", json={
            "mode": "yaml-content", "yaml_content": dsl.decode("utf-8"),
        }))
        if imported.get("status") != "completed":
            summary = {
                "status": imported.get("status"),
                "current_dsl_version": imported.get("current_dsl_version"),
                "imported_dsl_version": imported.get("imported_dsl_version"),
            }
            raise RuntimeError(f"The exact Dify DSL did not import cleanly: {json.dumps(summary)}")
        app_id = UUID(imported["app_id"])
        deps = response_data(client.get(f"apps/imports/{app_id}/check-dependencies"))
        if deps["leaked_dependencies"]:
            raise RuntimeError("Dify reported missing workflow plugin dependencies.")

        for target, headline in DECISIONS.items():
            expected = {"decision": headline + REPORT_DETAILS, "failed_cases": [3], "unscored_cases": [4]}
            outputs = run_workflow(
                client, f"apps/{app_id}/workflows/draft/run",
                {"cases_json": cases.decode("utf-8"), "target": target}, expected,
                expected_status="partial-succeeded",
            )
            runs[target] = {"status": "partial-succeeded", "outputs": outputs, "total_tokens": 0}

    print(json.dumps({
        "dsl_sha256": hashlib.sha256(dsl).hexdigest(),
        "cases_sha256": hashlib.sha256(cases).hexdigest(),
        "plugins": PLUGINS,
        "runs": runs,
    }))


if __name__ == "__main__":
    main()
