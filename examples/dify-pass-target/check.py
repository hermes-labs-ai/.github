"""Run with PyYAML and the sibling Dify plugin requirements installed."""

import runpy
import sys
import tempfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "evidence-review-dify"))
from tools.assess_coverage import assess_coverage

dsl = yaml.safe_load((HERE / "pass-target.yml").read_text(encoding="utf-8"))
graph = dsl["workflow"]["graph"]
start, tool, code, result, error = [node["data"] for node in graph["nodes"]]
assert [v["variable"] for v in start["variables"]] == [
    "planned",
    "scored",
    "passed",
    "target",
]
assert (
    tool["plugin_unique_identifier"]
    == dsl["dependencies"][0]["value"]["marketplace_plugin_unique_identifier"]
)
assert tool["tool_name"] == "assess_coverage"
assert tool["error_strategy"] == "fail-branch"
assert result["outputs"][0]["value_selector"] == ["3", "summary"]
assert error["outputs"][0]["value_selector"] == ["2", "error_message"]
assert result["outputs"][0]["variable"] != error["outputs"][0]["variable"]
with tempfile.TemporaryDirectory() as folder:
    program = Path(folder) / "decision.py"
    program.write_text(code["code"], encoding="utf-8")
    scope = runpy.run_path(str(program))


def run(planned, scored, passed, target):
    data = {
        "1": {"planned": planned, "scored": scored, "passed": passed, "target": target}
    }

    def resolve(selector):
        return data[selector[0]][selector[1]]

    parameters = {
        key: resolve(arg["value"]) if arg["type"] == "variable" else arg["value"]
        for key, arg in tool["tool_parameters"].items()
    }
    assert (
        parameters["independent_source_available"]
        is parameters["failures_inspected"]
        is False
    )
    data["2"] = assess_coverage(parameters)
    args = {v["variable"]: resolve(v["value_selector"]) for v in code["variables"]}
    return scope["main"](**args)["summary"]


assert "13 of the 20" in run(100, 80, 72, 85)
assert run(100, 80, 72, 72).startswith("Target met")
assert run(100, 80, 72, 93).startswith("Target missed")
assert run(100, 80, 72, 92).startswith("Unresolved")
assert run(100, 0, 0, 100).startswith("Unresolved")
assert run(3, 3, 2, 67).startswith("Target missed")
assert run(3, 3, 2, 66).startswith("Target met")
assert run(100, 80, 72, 85.5).startswith("Input error")
assert run(100, 80, 72, 101).startswith("Input error")
for inputs in [(10, 6, 7, 80), (10, 11, 9, 80), (0, 0, 0, 80), (10, 4.5, 2, 80)]:
    try:
        run(*inputs)
    except ValueError:
        continue
    raise AssertionError(inputs)
partial = run(3, 2, 2, 100)
assert partial.startswith("Unresolved") and "66.6667% to 100.0000%" in partial
assert run(3, 3, 3, 100).startswith("Target met")
assert run(3, 3, 2, 100).startswith("Target missed")
print("Passed 16 Dify decision and error cases")

# Check the exact workflow a reader imports, including the destination of each count.
export_dsl = yaml.safe_load((HERE / "coverage-workbook.yml").read_text(encoding="utf-8"))
dependency, = export_dsl["dependencies"]
identifier = dependency["value"]["marketplace_plugin_unique_identifier"]
assert dependency["type"] == "marketplace"
assert identifier.startswith("roli-lpci/evidence_review:0.2.0@")
workflow_file = HERE.parents[1] / ".github/workflows/dify-evidence-review.yml"
assert identifier in workflow_file.read_text(encoding="utf-8")
export_graph = export_dsl["workflow"]["graph"]
entry, exporter, download = export_graph["nodes"]
assert [node["data"]["type"] for node in (entry, exporter, download)] == ["start", "tool", "end"]
assert [(edge["source"], edge["target"]) for edge in export_graph["edges"]] == [
    (entry["id"], exporter["id"]), (exporter["id"], download["id"])
]
assert entry["data"]["variables"] == start["variables"]
settings = exporter["data"]
assert settings["plugin_unique_identifier"] == identifier
assert settings["tool_name"] == "coverage_workbook"
assert settings["tool_parameters"] == {
    name: {"type": "variable", "value": [entry["id"], key]}
    for name, key in (
        ("expected_cases", "planned"), ("observed_cases", "scored"),
        ("observed_passes", "passed"), ("target_percent", "target"),
    )
}
assert download["data"]["outputs"] == [
    {"variable": "files", "value_type": "array[file]", "value_selector": [exporter["id"], "files"]}
]
print("Verified the signed workbook tool, all four input mappings and file output")
