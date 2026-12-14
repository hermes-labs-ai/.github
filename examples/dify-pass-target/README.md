# Can the full evaluation meet its target?

A team requires an 85% pass rate. Of 100 planned cases, 80 have scores and
72 passed. The scored subset reached 90%, but the full result is **unresolved**.
At least 13 of the 20 missing outcomes must pass to reach 85%.

[Run the example on Dify Cloud](https://udify.app/workflow/DAO4wRRyDHMKQftM)
with the sample counts above. Dify may retain run history. Keep private
evaluation data out of the hosted example.

## Import into your own Dify workspace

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

## When missing results could change a release decision

Record why the missing cases have no score and whether they share a tool,
input type or failure mode. For a paid investigation,
[check what to include in a Hermes Labs review brief](https://hermes-labs.ai/services#evidence-review-mcp).
Keep raw traces and customer data out of the initial brief.
