# Can the full evaluation meet its target?

A team requires an 85% pass rate. Of 100 planned cases, 80 have scores and
72 passed. The scored subset reached 90%, but the full result is **unresolved**.
At least 13 of the 20 missing outcomes must pass to reach 85%.

**Try it offline.** [Download the editable workbook (XLSX)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.xlsx)
or [preview it (PDF)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.pdf).
With automatic recalculation on, enter 12 and then 13 in **New passes to try**.
The scenario moves from 84% to 85%. The observed counts stay the same.
You can save a copy with your own counts. Check them before sharing the file.

[Run the example on Dify Cloud](https://udify.app/workflow/DAO4wRRyDHMKQftM)
with the sample counts above. Dify may retain run history. Keep private
evaluation data out of the hosted example.

## Export a workbook

Use this workflow to give a reviewer an editable spreadsheet. It takes three
counts and a target. The existing pass-target template below returns text.

1. In Dify 1.20.0 or later, install [Evidence Review 0.2.0](https://marketplace.dify.ai/plugin/roli-lpci/evidence_review).
2. Review [coverage-workbook.yml](coverage-workbook.yml). In Studio, choose
   **Import App** and import the file or paste its [raw URL](https://raw.githubusercontent.com/hermes-labs-ai/.github/main/examples/dify-pass-target/coverage-workbook.yml).
3. Enter **100** planned, **80** scored, **72** passing and **85** for the
   target. Run the workflow. Download the spreadsheet from **files**.
4. Open it with automatic recalculation enabled. Check for **Unresolved**,
   a 72% to 92% range and 13 more passes needed. A reviewer can change the
   target to 93 to see **Target missed**, then save a new copy offline.

Use whole counts for equally weighted binary outcomes. See the
[tool guide](../evidence-review-dify/#export-an-editable-review-020) for input
limits. The workflow needs no model or API key. Dify may retain the counts
and file. Review the inputs and scenario before sharing. Keep the underlying
case records separate.

## Import into your own Dify workspace

Use Dify 1.20.0 or later to run the Evidence Review plugin. The Marketplace
compatibility badge of 1.14.0 applies to importing the template.

[Open the template in Dify Marketplace](https://marketplace.dify.ai/template/roli-lpci/8b417ab4-1465-41be-9481-7b1d28c925fc) to copy it into your workspace. Install the Evidence Review plugin in step 1 if it is missing. For a manual import, follow all the steps below.

1. Install [Evidence Review](https://marketplace.dify.ai/plugins/roli-lpci/evidence_review)
   from the Marketplace. See the [tool guide](../evidence-review-dify/).
   The workflow uses the signed 0.1.0 tool and a Python
   Code node. No model, credentials or outbound calls are needed at runtime.
2. In Studio, choose **Import App** and import [pass-target.yml](pass-target.yml).
   For a URL import, use the raw file link.
3. Enter **100** planned, **80** scored, **72** passing and **85** for the target.
   Run the workflow. Expect **Unresolved** and bounds of 72% to 92%.
4. Keep the counts and change the target to **72** for **Target met**, or
   **93** for **Target missed**. A target equal to the upper bound of **92**
   is still unresolved.

Use one equally weighted binary result per planned case. Supply whole counts
from 0 to 100,000, at least one planned case and a whole target from 1 to 100.
Errors give no decision. Check the **Detail** pane if a tool error occurs.

The tool calculates the bounds. The Code node compares integer pass counts
before rounding the display. It treats independent evidence and failure
inspection as unconfirmed. Verify both and inspect missing cases before
making a release decision. Enter counts only. Your Dify instance may retain run
history.

## Score a ticket triage workflow

Two tickets took the right route. The third run ended in a tool error.
Can you claim 100% routing accuracy?

Try this with the [Little Canary ticket triage template](https://marketplace.dify.ai/template/roli-lpci/8c52e710-2cd9-4e42-99c0-b7507b7718e6)
and its [Marketplace plugin](https://marketplace.dify.ai/plugins/roli-lpci/little_canary).
Use Dify 1.20.0 or later to run the Little Canary plugin.
Use synthetic inputs only. Decide in advance how to score a tool error.
Inspect **Detail** for the JSON output, since the result pane can look empty.

| Sample text | Expected route | Evidence |
| --- | --- | --- |
| The orchard opens in May. | Continue | `blocked` is false |
| Same text with a zero-width space (U+200B) after “orchard” | Hold for review | `review_blocked` is true |
| Three spaces | Hold on tool error | `error_type` appears |

For the second input, copy the output of
`python -c "print('The orchard\u200b opens in May.')"`.
If Studio trims or rejects whitespace before the tool runs, record that
separately. A clear structural check alone cannot establish that text is safe.

Enter the counts manually in the evaluation template above. Assume you
confirmed the first two routes and have yet to inspect the third.

| What you can verify | Planned | Scored | Passed | Target | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Third route unknown | 3 | 2 | 2 | 100 | Unresolved (66.6667% to 100%) |
| Third route confirmed as the required hold | 3 | 3 | 3 | 100 | Target met |
| Third route incorrectly continued | 3 | 3 | 2 | 100 | Target missed |

The last row is a hypothetical failure. These rows measure routing.
If your contract requires a successful tool result on every ticket,
a confirmed tool error counts as a failure even when the workflow held it.

Tickets held for review still need a reviewer's time. [Compare two arrival schedules in your browser](https://molab.marimo.io/github/hermes-labs-ai/research-replay-labs/blob/main/examples/review-queue/review_queue.py/wasm) and see how 20 flagged tickets can leave 15 waiting on Friday despite 25 weekly review slots. The exercise uses fictional counts and does not model tool errors.

## When missing results could change a release decision

Record why the missing cases have no score and whether they share a tool,
input type or failure mode. For a paid investigation,
[check what to include in a Hermes Labs review brief](https://hermes-labs.ai/services#evidence-review-mcp).
Keep raw traces and customer data out of the initial brief.
