"""Create an offline, editable review from four validated integers."""

from collections.abc import Generator
from datetime import datetime
from io import BytesIO
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from tools.assess_coverage import case_count
from xlsxwriter import Workbook

MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def workbook(planned: int, scored: int, passed: int, target: int) -> bytes:
    n = case_count(planned, "expected_cases", 1)
    s = case_count(scored, "observed_cases")
    p = case_count(passed, "observed_passes")
    t = case_count(target, "target_percent", 1)
    if s > n or p > s:
        raise ValueError("Use passes ≤ scored cases ≤ planned cases.")
    if t > 100:
        raise ValueError("target_percent must be a whole number from 1 to 100.")
    missing = n - s
    needed = (n * t + 99) // 100
    extra = max(0, needed - p)
    decision = "Target met" if not extra else "Target missed" if extra > missing else "Unresolved"
    stream = BytesIO()
    with Workbook(stream, {"in_memory": True, "strings_to_urls": False}) as book:
        book.set_properties({"title": "Evaluation coverage", "created": datetime(2026, 12, 15)})
        ws = book.add_worksheet("Coverage")
        ws.hide_gridlines(2)
        ws.set_column("A:A", 3)
        ws.set_column("B:B", 28)
        ws.set_column("C:C", 21)
        ws.set_column("D:D", 58)
        ws.set_default_row(24)
        ws.set_paper(9)
        ws.fit_to_pages(1, 1)
        ws.print_area("B2:D28")
        ws.center_horizontally()

        def style(bg, fg, **kw):
            return book.add_format(
                dict(
                    font_name="Calibri",
                    font_size=11,
                    valign="vcenter",
                    bg_color=bg,
                    font_color=fg,
                    indent=1,
                )
                | kw
            )

        dark = style("#17384A", "#FFFFFF", bold=True)
        label = style("#F1F5F7", "#183947", bold=True)
        text = style("#F1F5F7", "#345061", text_wrap=True)
        edit = style("#DAEDFF", "#104785", bold=True, align="center", indent=0)
        number = style("#E1F4EF", "#145345", bold=True, align="center", indent=0)
        rate = style("#E1F4EF", "#145345", bold=True, align="center", indent=0, num_format="0.00%")
        link = style("#E8F1FA", "#124F81", underline=True)
        ws.merge_range(
            "B2:D2",
            "Evaluation coverage   /   Can the full plan meet its target?",
            style("#17384A", "#FFFFFF", bold=True, font_size=16),
        )
        ws.set_row(1, 36)
        ws.merge_range(
            "B3:D3",
            "Edit blue cells. Count each planned case once. Use equally weighted pass or fail results.",
            text,
        )

        def row(i, name, hint):
            ws.write(f"B{i}", name, label)
            ws.write(f"D{i}", hint, text)
            ws.set_row(i - 1, 31)

        ws.merge_range("B5:D5", "01    Observed counts and decision rule", dark)
        for i, name, value, hint, low, high in [
            (6, "Planned cases", n, "Use the original plan, including any unscored cases.", 1, 100000),
            (7, "Scored cases", s, "Count both correct and incorrect answers with a grade.", 0, "=C6"),
            (8, "Passing cases", p, "Enter only confirmed passes among scored cases.", 0, "=C7"),
            (9, "Target (%)", t, "Enter 85 for 85%. Meeting the target exactly counts.", 1, 100),
        ]:
            row(i, name, hint)
            ws.write_number(f"C{i}", value, edit)
            ws.data_validation(
                f"C{i}",
                {
                    "validate": "integer",
                    "criteria": "between",
                    "minimum": low,
                    "maximum": high,
                    "ignore_blank": False,
                    "error_message": hint,
                },
            )

        ws.merge_range("B11:D11", "02    Decision on the full plan", dark)
        valid = (
            "AND(COUNT(C6:C9)=4,C6=INT(C6),C7=INT(C7),C8=INT(C8),C9=INT(C9),"
            "C6>=1,C6<=100000,C7<=C6,C8<=C7,C8>=0,C9>=1,C9<=100)"
        )
        row(
            12,
            "Input check",
            "Use whole numbers. Keep passes ≤ scored ≤ planned and the target between 1 and 100.",
        )
        ws.write_formula(
            "C12", f'=IFERROR(IF({valid},"Ready","Check inputs"),"Check inputs")', number, "Ready"
        )

        def result(i, name, formula, value, hint, fmt=number):
            row(i, name, hint)
            ws.write_formula(f"C{i}", f'=IF(C12="Ready",{formula},"—")', fmt, value)

        result(13, "Coverage", "C7/C6", s / n, "Share of the plan with a score.", rate)
        result(
            14,
            "Pass rate among scored",
            'IF(C7=0,"Undefined",C8/C7)',
            p / s if s else "Undefined",
            "This excludes every unscored case.",
            rate,
        )
        result(
            15,
            "Unscored cases",
            "C6-C7",
            missing,
            "Check the original records to learn why scores are absent.",
        )
        result(16, "Lowest possible rate", "C8/C6", p / n, "If all unscored cases fail.", rate)
        result(
            17,
            "Highest possible rate",
            "(C8+C15)/C6",
            (p + missing) / n,
            "If all unscored cases pass.",
            rate,
        )
        result(
            18,
            "Passes required",
            "INT((C6*C9+99)/100)",
            needed,
            "The target is rounded up to a whole number of passes.",
        )
        result(
            19,
            "Further passes needed",
            "MAX(0,C18-C8)",
            extra,
            "Compare this with the number of unscored cases.",
        )
        result(
            20,
            "Full-plan decision",
            'IF(C19=0,"Target met",IF(C19>C15,"Target missed","Unresolved"))',
            decision,
            "Based on exact counts. Displayed percentages can round to the same value.",
        )
        ws.merge_range("B22:D22", "03    Test a scenario without changing the observed results", dark)
        row(23, "New passes to try", "How many unscored cases pass? Assume the rest fail.")
        ws.write_number("C23", 0, edit)
        ws.data_validation(
            "C23",
            {
                "validate": "integer",
                "criteria": "between",
                "minimum": 0,
                "maximum": "=C15",
                "ignore_blank": False,
            },
        )
        result(
            24,
            "Hypothetical rate",
            'IFERROR(IF(AND(ISNUMBER(C23),C23=INT(C23),C23>=0,C23<=C15),(C8+C23)/C6,"Check scenario"),"Check scenario")',
            p / n,
            "A hypothetical outcome only. Scenario changes leave the decision above intact.",
            rate,
        )
        ws.merge_range(
            "B26:D26",
            "Review before sharing. This file contains the counts, target and scenario. It cannot verify the original evidence.",
            text,
        )
        ws.set_row(25, 32)
        ws.merge_range("B27:D27", "", link)
        ws.write_url(
            "B27",
            "https://marketplace.dify.ai/plugin/roli-lpci/evidence_review",
            link,
            "Source tool   /   Evidence Review in Dify Marketplace",
        )
        ws.merge_range("B28:D28", "", link)
        ws.write_url(
            "B28",
            "https://hermes-labs-ai.github.io/eval-coverage-check-action/#replay",
            link,
            "Investigate missing scores   /   Try synthetic examples in the browser",
        )
    return stream.getvalue()


class CoverageWorkbookTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        blob = workbook(
            *(
                tool_parameters.get(k)
                for k in ("expected_cases", "observed_cases", "observed_passes", "target_percent")
            )
        )
        yield self.create_blob_message(blob=blob, meta={"mime_type": MIME, "filename": "coverage.xlsx"})
