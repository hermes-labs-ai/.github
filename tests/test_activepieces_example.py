import json
import unittest
from pathlib import Path


class ActivepiecesExampleTests(unittest.TestCase):
    def test_manual_flow_and_bindings(self):
        root = Path(__file__).resolve().parents[1]
        path = root / "examples/evidence-review-activepieces/incident-handoff.json"
        flow, = json.loads(path.read_text(encoding="utf-8"))["flows"]
        trigger = flow["trigger"]
        self.assertEqual(trigger["settings"]["pieceName"], "@activepieces/piece-manual-trigger")
        self.assertEqual(trigger["settings"]["triggerName"], "manual_trigger")
        self.assertEqual(trigger["settings"]["input"], {})
        step = trigger
        for number in range(1, 4):
            step = step["nextAction"]
            self.assertEqual(step["name"], f"step_{number}")
            self.assertEqual(step["type"], "CODE")
            self.assertFalse(step["skip"])
            settings = step["settings"]
            self.assertEqual(settings["sourceCode"]["packageJson"], "{}")
            self.assertFalse(settings["errorHandlingOptions"]["continueOnFailure"]["value"])
        self.assertNotIn("nextAction", step)
        check = trigger["nextAction"]["nextAction"]
        self.assertEqual(check["settings"]["input"], {"request": "{{step_1['output']}}"})
        self.assertEqual(step["settings"]["input"], {"body": "{{step_2['output']['body']}}"})
