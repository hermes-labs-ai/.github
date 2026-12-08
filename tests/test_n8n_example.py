from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "evidence-review-n8n"
WORKFLOW = EXAMPLE / "evidence-review-brief-check.json"
MANIFEST = ROOT / "registry" / "evidence-review" / "server.json"

TOOL_FIELDS = {
    "system_identified": "boolean",
    "expected_behavior_described": "boolean",
    "observed_behavior_described": "boolean",
    "evidence": "string",
}
EVIDENCE_VALUES = {"shareable_reproduction", "shareable_failing_record", "restricted", "none"}
ALLOWED_TYPES = {
    "n8n-nodes-base.manualTrigger",
    "n8n-nodes-base.set",
    "n8n-nodes-base.stickyNote",
    "@n8n/n8n-nodes-langchain.mcpClient",
}


class N8nEvidenceReviewExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        cls.nodes = {node["name"]: node for node in cls.workflow["nodes"]}

    def test_only_reviewed_node_types_and_no_credentials(self) -> None:
        self.assertEqual(len(self.nodes), len(self.workflow["nodes"]))
        for node in self.workflow["nodes"]:
            self.assertIn(node["type"], ALLOWED_TYPES, node["name"])
            self.assertNotIn("credentials", node, node["name"])
        self.assertNotIn("meta", self.workflow)
        self.assertEqual(self.workflow["pinData"], {})

    def test_each_step_keeps_its_node_type_and_version(self) -> None:
        steps = {
            name: (node["type"], node["typeVersion"])
            for name, node in self.nodes.items()
            if node["type"] != "n8n-nodes-base.stickyNote"
        }
        self.assertEqual(
            steps,
            {
                "When clicking 'Execute workflow'": ("n8n-nodes-base.manualTrigger", 1),
                "Set readiness flags": ("n8n-nodes-base.set", 3.4),
                "Check brief readiness": ("@n8n/n8n-nodes-langchain.mcpClient", 1.1),
                "Summarize missing details": ("n8n-nodes-base.set", 3.4),
            },
        )

    def test_runs_only_from_one_manual_trigger(self) -> None:
        self.assertIs(self.workflow["active"], False)
        triggers = [n for n in self.workflow["nodes"] if n["type"].lower().endswith("trigger")]
        self.assertEqual([n["type"] for n in triggers], ["n8n-nodes-base.manualTrigger"])

    def test_nodes_run_as_one_chain(self) -> None:
        chain = [
            "When clicking 'Execute workflow'",
            "Set readiness flags",
            "Check brief readiness",
            "Summarize missing details",
        ]
        connections = self.workflow["connections"]
        self.assertEqual(set(connections), set(chain[:-1]))
        for source, target in zip(chain, chain[1:]):
            self.assertEqual(
                connections[source],
                {"main": [[{"node": target, "type": "main", "index": 0}]]},
            )

    def test_mcp_call_uses_listed_public_endpoint_without_auth(self) -> None:
        params = self.nodes["Check brief readiness"]["parameters"]
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(manifest["remotes"][0]["type"], "streamable-http")
        self.assertEqual(params["endpointUrl"], manifest["remotes"][0]["url"])
        self.assertEqual(params["serverTransport"], "httpStreamable")
        self.assertEqual(params["authentication"], "none")
        self.assertEqual(params["tool"]["value"], "check_evidence_review_brief")
        self.assertEqual(params["inputMode"], "json")
        fields = ", ".join(f"{field}: $json.{field}" for field in TOOL_FIELDS)
        self.assertEqual(params["jsonInput"], "={{ { " + fields + " } }}")

    def test_readiness_flags_are_synthetic_tool_inputs(self) -> None:
        assignments = self.nodes["Set readiness flags"]["parameters"]["assignments"]["assignments"]
        self.assertEqual({a["name"]: a["type"] for a in assignments}, TOOL_FIELDS)
        values = {a["name"]: a["value"] for a in assignments}
        self.assertIn(values["evidence"], EVIDENCE_VALUES)
        for field, kind in TOOL_FIELDS.items():
            if kind == "boolean":
                self.assertIsInstance(values[field], bool)

    def test_readme_names_the_published_file(self) -> None:
        readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
        raw = (
            "https://raw.githubusercontent.com/hermes-labs-ai/.github/main/"
            "examples/evidence-review-n8n/evidence-review-brief-check.json"
        )
        self.assertIn(raw, readme)


if __name__ == "__main__":
    unittest.main()
