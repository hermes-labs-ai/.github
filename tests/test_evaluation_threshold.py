"""Exercise the actual workflow decision code with the saved request counts."""

import json
from pathlib import Path
import subprocess
import unittest


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
WORKFLOW = EXAMPLES / "evidence-review-n8n/threshold-review.json"
COLLECTION = EXAMPLES / "evidence-review-postman/postman/collections/coverage"
SERVER = "https://hermes-labs.ai/api/mcp"
TOOL = "assess_evidence_coverage"


class ThresholdExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flow = json.loads(WORKFLOW.read_text())
        cls.nodes = {n["name"]: n for n in cls.flow["nodes"]}

    def test_manual_workflow_with_local_outputs(self):
        self.assertFalse(self.flow["active"])
        self.assertFalse(self.flow["pinData"])
        types = [n["type"] for n in self.flow["nodes"]]
        client_type = "@n8n/n8n-nodes-langchain.mcpClient"
        self.assertEqual(types.count(client_type), 1)
        self.assertEqual(types.count("n8n-nodes-base.manualTrigger"), 1)
        self.assertEqual(types.count("n8n-nodes-base.code"), 1)
        self.assertEqual(
            set(types),
            {client_type}
            | {
                "n8n-nodes-base." + t
                for t in ("manualTrigger", "stickyNote", "set", "code", "if")
            },
        )
        for node in self.flow["nodes"]:
            self.assertNotIn("credentials", node)
        client = self.nodes["Calculate coverage"]["parameters"]
        self.assertEqual(client["endpointUrl"], SERVER)
        self.assertEqual(client["authentication"], "none")
        self.assertEqual(client["tool"]["value"], TOOL)
        self.assertNotIn("target_percent", client["jsonInput"])
        branches = self.flow["connections"]["Review required?"]["main"]
        ends = ["Manual review card", "Report resolved threshold"]
        self.assertEqual(
            [[edge["node"] for edge in branch] for branch in branches],
            [[name] for name in ends],
        )
        for name in ends:
            self.assertNotIn(name, self.flow["connections"])
            self.assertEqual(self.nodes[name]["type"], "n8n-nodes-base.set")

    def test_three_requests_and_workflow_decisions(self):
        paths = sorted(COLLECTION.glob("*.request.yaml"))
        self.assertEqual(len(paths), 3)
        counts = self.nodes["Evaluation counts"]["parameters"]["assignments"][
            "assignments"
        ]
        defaults = {item["name"]: item["value"] for item in counts}
        self.assertEqual(defaults.pop("target_percent"), 85)
        cases = []
        for i, (path, (scored, passed, status)) in enumerate(
            zip(
                paths,
                [
                    (80, 72, "unresolved"),
                    (95, 85, "target_met"),
                    (95, 79, "target_missed"),
                ],
            )
        ):
            header, body = path.read_text().split("message: |-\n")
            self.assertIn(f"url: {SERVER}\n", header)
            self.assertIn("auth:\n  type: noauth\n", header)
            message = json.loads(body)
            self.assertEqual(message["method"], "tools/call")
            self.assertEqual(message["params"]["name"], TOOL)
            args = message["params"]["arguments"]
            self.assertEqual(
                args,
                dict(
                    expected_cases=100,
                    observed_cases=scored,
                    observed_passes=passed,
                    failures_inspected=False,
                    independent_source_available=True,
                ),
            )
            if i == 0:
                self.assertEqual(args, defaults)
            cases.append([passed, 100 - scored, 85, status])
        cases.extend(
            [
                [72, 20, 72, "target_met"],
                [72, 20, 92, "unresolved"],
                [72, 20, 93, "target_missed"],
                [72, 20, 110, "invalid_target"],
                [72, 20, 72.5, "invalid_target"],
                [0, 100, 0, "target_met"],
                [100, 0, 100, "target_met"],
                [0, 100, 100, "unresolved"],
            ]
        )
        code = self.nodes["Compare exact counts"]["parameters"]["jsCode"]
        runner = (
            """
const assert = require("node:assert/strict");
const decide = ($json) => {
"""
            + code
            + """
};
for (const [observed_passes, missing_cases, target_percent, expected] of JSON.parse(process.argv[1])) {
  const input = {expected_cases: 100, observed_passes, missing_cases, target_percent};
  const {json} = decide(input);
  assert.equal(json.status, expected);
  assert.equal(json.review_required, ["invalid_target", "unresolved"].includes(expected));
}
"""
        )
        subprocess.run(
            ["node", "-e", runner, json.dumps(cases)], check=True, timeout=10
        )
