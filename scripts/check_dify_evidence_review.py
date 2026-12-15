"""Check the Dify adapter through the pinned SDK without network or Dify credentials."""

import json
from io import BytesIO
from xml.etree import ElementTree
from zipfile import ZipFile
import os
import socket
import sys
from importlib.metadata import version
from pathlib import Path
from unittest.mock import Mock, patch

from dify_plugin import DifyPluginEnv
from dify_plugin.core.plugin_registration import PluginRegistration
from dify_plugin.core.runtime import Session
from dify_plugin.entities.tool import ToolRuntime


PLUGIN = Path(__file__).resolve().parents[1] / "examples" / "evidence-review-dify"
COMPLETE_FLAGS = {"failures_inspected": True, "independent_source_available": True}


def main():
    assert version("dify-plugin") == "0.11.1"
    os.chdir(PLUGIN)
    sys.path.insert(0, str(PLUGIN))
    with (
        patch.object(socket.socket, "connect", side_effect=AssertionError("network request")),
        patch.object(socket.socket, "connect_ex", side_effect=AssertionError("network request")),
        patch.object(socket, "getaddrinfo", side_effect=AssertionError("DNS request")),
    ):
        registration = PluginRegistration(DifyPluginEnv())
        assert list(registration.tools_mapping) == ["evidence_review"]
        _, _, tools = registration.tools_mapping["evidence_review"]
        assert set(tools) == {"assess_coverage", "coverage_workbook"}
        definition, tool_class = tools["assess_coverage"]
        assert set(definition.output_schema["properties"]) == {
            "coverage", "missing_cases", "pass_rate_bounds", "gaps", "limitation"
        }
        session = Mock(spec=Session)
        tool = tool_class(
            runtime=ToolRuntime(credentials={}, user_id=None, session_id=None), session=session
        )

        def run(expected, observed, **fields):
            parameters = {"expected_cases": expected, "observed_cases": observed, **COMPLETE_FLAGS}
            parameters.update(fields)
            outputs = {}
            for message in tool.invoke(parameters):
                data = message.model_dump(mode="json")
                assert data["type"] == "variable", data
                variable = data["message"]
                outputs[variable["variable_name"]] = variable["variable_value"]
            return outputs

        incomplete = run(100, 80, observed_passes=72)
        assert incomplete["coverage"] == 0.8 and incomplete["missing_cases"] == 20, incomplete
        assert incomplete["pass_rate_bounds"] == {"minimum": 0.72, "maximum": 0.92}, incomplete
        assert len(incomplete["gaps"]) == 1, incomplete

        omitted_passes = run(
            100, 80, independent_source_available=False, failures_inspected=False
        )
        assert len(omitted_passes["gaps"]) == 3 and "pass_rate_bounds" not in omitted_passes

        none_scored = run(100, 0, observed_passes=0)
        assert none_scored["pass_rate_bounds"] == {"minimum": 0.0, "maximum": 1.0}
        fully_scored = run(100, 100, observed_passes=72)
        assert fully_scored["pass_rate_bounds"] == {"minimum": 0.72, "maximum": 0.72}
        assert fully_scored["gaps"] == []

        invalid = [
            (100, 101, {}, "observed_cases cannot exceed expected_cases"),
            (100, 80, {"observed_passes": 81}, "observed_passes cannot exceed observed_cases"),
            (0, 0, {}, "expected_cases must be a whole number"),
            (100_001, 0, {}, "expected_cases must be a whole number"),
            (1.5, 0, {}, "expected_cases must be a whole number"),
            (True, 0, {}, "expected_cases must be a whole number"),
            (100, 80, {"failures_inspected": "yes"}, "failures_inspected must be true or false"),
        ]
        for expected, observed, fields, message in invalid:
            try:
                run(expected, observed, **fields)
            except ValueError as error:
                assert message in str(error), error
            else:
                raise AssertionError(f"Invalid input succeeded: {message}")
        _, export_class = tools["coverage_workbook"]
        exporter = export_class(
            runtime=ToolRuntime(credentials={}, user_id=None, session_id=None), session=session
        )

        def export(n, s, p, t):
            messages = list(exporter.invoke({
                "expected_cases": n, "observed_cases": s, "observed_passes": p, "target_percent": t,
            }))
            assert len(messages) == 1
            doc = messages[0]
            assert doc.type.value == "blob" and doc.meta["filename"] == "coverage.xlsx"
            assert doc.meta["mime_type"] == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            with ZipFile(BytesIO(doc.message.blob)) as package:
                assert not any("vba" in f.lower() or "externalLinks" in f for f in package.namelist())
                sheet = ElementTree.fromstring(package.read("xl/worksheets/sheet1.xml"))
                links = ElementTree.fromstring(package.read("xl/worksheets/_rels/sheet1.xml.rels"))
                assert {item.get("Target") for item in links} == {
                    "https://marketplace.dify.ai/plugin/roli-lpci/evidence_review",
                    "https://hermes-labs-ai.github.io/eval-coverage-check-action/",
                }
                assert len(sheet.findall(".//{*}dataValidation")) == 5
                assert len(sheet.findall(".//{*}f")) == 10
                return {c.get("r"): c.findtext("{*}v") for c in sheet.findall(".//{*}c")}

        display = export(100.0, 80, 72, 85)
        assert display["C20"] == "Unresolved" and display["C19"] == "13"
        assert float(display["C16"]) == 0.72 and float(display["C17"]) == 0.92
        assert export(100, 80, 72, 72)["C20"] == "Target met"
        assert export(100, 80, 72, 92)["C20"] == "Unresolved"
        assert export(100, 80, 72, 93)["C20"] == "Target missed"
        assert export(1, 0, 0, 100)["C14"] == "Undefined"
        assert export(3, 3, 2, 67)["C20"] == "Target missed"
        assert export(99999, 99999, 84999, 85)["C20"] == "Target missed"
        for args in [(1, 2, 1, 90), (1, 1, 2, 1), (0, 0, 0, 1), (10, 6, 1, 0),
                     (10, 6, 1, 101), (10, 6, None, 50), (10, 5, 1, 2.5), (10, 5, 1, "=A1")]:
            try:
                export(*args)
            except ValueError:
                pass
            else:
                raise AssertionError(f"Invalid workbook values succeeded: {args}")
        assert not session.mock_calls, session.mock_calls
        print(json.dumps({"dify_sdk": version("dify-plugin"), "assessment_cases": 11, "workbook_cases": 15, "example": incomplete}))


if __name__ == "__main__":
    main()
