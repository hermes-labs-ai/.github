from __future__ import annotations

import unittest
import urllib.error
from email.message import Message
from unittest.mock import patch

from scripts.check_profile import EXPECTED_DOIS, PROFILE, check_local, check_pypi_currentness, compare_site_dois


class ProfileTruthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.profile = PROFILE.read_text(encoding="utf-8")

    def test_current_profile_passes(self) -> None:
        self.assertEqual(check_local(self.profile), [])

    def test_tool_choice_and_general_inquiries_keep_distinct_destinations(self) -> None:
        services = self.profile.split("## What we do\n", 1)[1].split("\n## ", 1)[0]
        links = {
            "Check the recorded calls against the two tasks": (
                "https://lintlang.ai/docs/concepts#check-tool-choice-after-a-clean-scan"
            ),
            "Ask about a paid diagnosis": "https://hermes-labs.ai/?lead_origin=lintlang-diagnosis#written-brief",
            "Send a brief for another workflow": "https://hermes-labs.ai/#written-brief",
        }
        for label, url in links.items():
            with self.subTest(label=label):
                self.assertIn(f"[{label}]({url})", services)

    def test_hidden_doi_does_not_replace_visible_link(self) -> None:
        changed = self.profile.replace(
            "https://doi.org/10.5281/zenodo.21659634",
            "https://example.com/not-the-paper)<!-- 10.5281/zenodo.21659634 -->",
            1,
        )
        self.assertTrue(check_local(changed))

    def test_retargeted_title_fails(self) -> None:
        changed = self.profile.replace("The Generative Horizon", "A Different Paper", 1)
        self.assertTrue(check_local(changed))

    def test_hidden_duplicate_doi_fails(self) -> None:
        changed = self.profile.replace(
            "## Contributions beyond Hermes Labs",
            "<!-- 10.5281/zenodo.21659634 -->\n\n## Contributions beyond Hermes Labs",
            1,
        )
        self.assertTrue(check_local(changed))

    def test_front_matter_requires_what_we_do_heading(self) -> None:
        for replacement in ("", "## Our work"):
            with self.subTest(replacement=replacement):
                changed = self.profile.replace("## What we do", replacement, 1)
                self.assertIn("missing section: What we do", check_local(changed))

    def test_catalog_link_after_boundary_fails(self) -> None:
        cta = "**[Browse the open-source catalog](https://hermes-labs.ai/open-source)**"
        changed = self.profile.replace(cta, "", 1).replace("## What we do", "## What we do\n\n" + cta, 1)
        self.assertIn("front matter does not provide the canonical open-source catalog CTA", check_local(changed))

    def test_front_matter_keeps_canonical_catalog_link(self) -> None:
        changed = self.profile.replace(
            "**[Browse the open-source catalog](https://hermes-labs.ai/open-source)**",
            "Browse the tools",
            1,
        )
        self.assertTrue(check_local(changed))

    def test_machine_discovery_routes_are_required(self) -> None:
        changed = self.profile.replace("https://hermes-labs.ai/software-catalog.json", "https://example.com/x", 1)
        self.assertTrue(any("machine discovery" in error for error in check_local(changed)))

    def test_undated_hard_merge_count_fails(self) -> None:
        for claim in ("48 merged upstream contributions", "54 upstream merges"):
            with self.subTest(claim=claim):
                self.assertTrue(check_local(self.profile + "\n" + claim + "\n"))
        self.assertEqual(check_local(self.profile + "\n57 merged in the 29 September 2026 census\n"), [])

    def test_live_index_allows_additional_version_dois(self) -> None:
        self.assertEqual(compare_site_dois(EXPECTED_DOIS | {"10.5281/zenodo.99999999"}), [])

    def test_live_index_missing_profile_doi_fails(self) -> None:
        missing = set(EXPECTED_DOIS)
        missing.pop()
        self.assertTrue(compare_site_dois(missing))


class PypiCurrentnessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.pinned = {"https://github.com/hermes-labs-ai/lintlang": ("lintlang", "0.5.3")}

    def test_matching_version_passes(self) -> None:
        with patch("scripts.check_profile.pypi_latest_version", return_value="0.5.3"):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_stale_pin_fails_closed(self) -> None:
        with patch("scripts.check_profile.pypi_latest_version", return_value="0.6.0"):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(warnings, [])
        self.assertEqual(len(errors), 1)
        self.assertIn("lintlang==0.5.3", errors[0])
        self.assertIn("PyPI latest is 0.6.0", errors[0])

    def test_registry_5xx_is_a_warning_not_a_stale_pin_error(self) -> None:
        http_error = urllib.error.HTTPError(
            url="https://pypi.org/pypi/lintlang/json",
            code=503,
            msg="Service Unavailable",
            hdrs=Message(),
            fp=None,
        )
        with patch("scripts.check_profile.pypi_latest_version", side_effect=http_error):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("HTTP 503", warnings[0])

    def test_registry_404_is_a_warning_not_a_stale_pin_error(self) -> None:
        http_error = urllib.error.HTTPError(
            url="https://pypi.org/pypi/lintlang/json",
            code=404,
            msg="Not Found",
            hdrs=Message(),
            fp=None,
        )
        with patch("scripts.check_profile.pypi_latest_version", side_effect=http_error):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("not a confirmed stale pin", warnings[0])

    def test_network_failure_is_a_warning_not_a_stale_pin_error(self) -> None:
        with patch(
            "scripts.check_profile.pypi_latest_version",
            side_effect=urllib.error.URLError("temporary failure in name resolution"),
        ):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("temporarily unavailable", warnings[0])

    def test_malformed_registry_response_is_a_warning(self) -> None:
        with patch("scripts.check_profile.pypi_latest_version", side_effect=KeyError("info")):
            errors, warnings = check_pypi_currentness(self.pinned)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)

if __name__ == "__main__":
    unittest.main()
