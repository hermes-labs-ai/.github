import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "evidence-review-claude-managed-agents"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class ManagedAgentsExampleTests(unittest.TestCase):
    def test_only_the_coverage_tool_can_request_approval(self):
        agent = read_json(EXAMPLE / "agent.json")
        manifest = read_json(ROOT / "registry/evidence-review/server.json")
        self.assertEqual(
            set(agent), {"name", "model", "system", "mcp_servers", "tools"}
        )
        self.assertEqual(
            agent["mcp_servers"],
            [
                {
                    "name": "evidence-review",
                    "type": "url",
                    "url": manifest["remotes"][0]["url"],
                }
            ],
        )
        self.assertEqual(
            agent["tools"],
            [
                {
                    "type": "mcp_toolset",
                    "mcp_server_name": "evidence-review",
                    "default_config": {"enabled": False},
                    "configs": [
                        {
                            "name": "assess_evidence_coverage",
                            "enabled": True,
                            "permission_policy": {"type": "always_ask"},
                        }
                    ],
                }
            ],
        )

    def test_sample_has_only_aggregate_inputs_and_straddles_target(self):
        sample = read_json(EXAMPLE / "sample.json")
        self.assertEqual(sample["method"], "tools/call")
        self.assertEqual(sample["params"]["name"], "assess_evidence_coverage")
        args = sample["params"]["arguments"]
        self.assertEqual(
            args,
            {
                "expected_cases": 100,
                "observed_cases": 80,
                "observed_passes": 72,
                "independent_source_available": True,
                "failures_inspected": False,
            },
        )
        total = args["expected_cases"]
        passed = args["observed_passes"]
        missing = total - args["observed_cases"]
        self.assertLess(passed / total, 0.85)
        self.assertGreater((passed + missing) / total, 0.85)
