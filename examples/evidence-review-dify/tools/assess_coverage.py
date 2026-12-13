from collections.abc import Generator, Mapping
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage


MAX_CASES = 100_000


def case_count(value: Any, field: str, minimum: int = 0) -> int:
    if (
        type(value) not in (int, float)
        or not minimum <= value <= MAX_CASES
        or int(value) != value
    ):
        raise ValueError(f"{field} must be a whole number from {minimum} to {MAX_CASES}.")
    return int(value)


def evidence_flag(value: Any, field: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{field} must be true or false.")
    return value


def assess_coverage(parameters: Mapping[str, Any]) -> dict[str, Any]:
    expected = case_count(parameters.get("expected_cases"), "expected_cases", minimum=1)
    observed = case_count(parameters.get("observed_cases"), "observed_cases")
    raw_passes = parameters.get("observed_passes")
    passes = None if raw_passes is None else case_count(raw_passes, "observed_passes")
    independent = evidence_flag(
        parameters.get("independent_source_available"), "independent_source_available"
    )
    failures_inspected = evidence_flag(parameters.get("failures_inspected"), "failures_inspected")

    if observed > expected:
        raise ValueError("observed_cases cannot exceed expected_cases.")
    if passes is not None and passes > observed:
        raise ValueError("observed_passes cannot exceed observed_cases.")

    missing = expected - observed
    gaps = []
    if missing:
        gaps.append("Inspect the missing cases before treating aggregate results as complete.")
    if not independent:
        gaps.append("Find evidence independent of the report to check its results.")
    if not failures_inspected:
        gaps.append("Inspect individual failures or missing cases; record whether none exist.")

    assessment = {
        "coverage": observed / expected,
        "missing_cases": missing,
        "gaps": gaps,
        "limitation": "Based only on supplied counts and flags. Coverage is not accuracy and this tool does not verify evidence.",
    }
    if passes is not None:
        assessment["pass_rate_bounds"] = {
            "minimum": passes / expected,
            "maximum": (passes + missing) / expected,
        }
    return assessment


class AssessCoverageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        for name, value in assess_coverage(tool_parameters).items():
            yield self.create_variable_message(name, value)
