"""Keep the native MCP status check specific to this server and transport."""

import unittest

from scripts.check_public_install import connected


class ConnectionTests(unittest.TestCase):
    def test_client_status_lines(self):
        for label in ["evidence-review", "evidence-review (from hermes-evidence-review)"]:
            line = f"✓ {label}: https://hermes-labs.ai/api/mcp (http) - Connected"
            with self.subTest(label=label):
                self.assertTrue(connected("Configured servers:\n  " + line + "\n"))
                for wrong in ("Disconnected", "Not Connected", "Connected previously"):
                    self.assertFalse(connected(line.replace("Connected", wrong)))
                self.assertFalse(connected(line.replace("(http)", "(sse)")))
                self.assertFalse(connected(line.replace("/api/mcp", "/other")))
                self.assertFalse(connected(line.replace("✓ evidence-review", "✓ other")))
