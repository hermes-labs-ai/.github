# Evidence Review for Dify

Use Evidence Review after an evaluation step to check how much of the planned
test set was scored. The tool reports missing cases and, for equally weighted
pass/fail tests, the lowest and highest pass rates consistent with the results
you have.

## Try a release decision

For a text result, [import Evaluation Pass Rate Check](https://marketplace.dify.ai/template/roli-lpci/8b417ab4-1465-41be-9481-7b1d28c925fc).
The Marketplace badge for Dify 1.14.0 covers template import. Use Dify 1.20.0
or later to run the plugin. For an editable spreadsheet, use the separate
[workbook workflow](../dify-pass-target/#export-a-workbook) with Evidence Review 0.2.0.

Try 100 planned, 80 scored, 72 passing and an 85% target. Both workflows
show **Unresolved**. The full pass rate could be 72% to 92%. At least 13 of
the 20 missing cases must pass to reach the target.

## Checking the four-ticket template?

Open the [ticket-routing walkthrough](https://github.com/hermes-labs-ai/.github/tree/128edc666bd19ce6ced49f081ab62e89dbd07c86/examples/dify-ticket-routing-qa)
for the original inputs, plugin versions and Dify 1.14 import warning.
Case 3 deliberately pairs a ticket with a label that differs from its route.
Case 4 has no score. Two tickets passed, so the rate across all four could
be 50% or 75%. The 75% target is unresolved.

## Assess evaluation coverage

1. Install Evidence Review in Dify 1.20.0 or later. The package requires normal
   Marketplace and Python package access at install time. The tool runs inside
   Dify with zero credentials and zero external network connections at runtime.
2. Add **Assess evaluation coverage** as a Tool node. Map the planned case
   count, scored case count, and the two evidence flags. Map the passing case
   count if you measured it.
3. Map `missing_cases` and `gaps` to a review branch or include them in the
   evaluation report. Route input errors according to your workflow policy.

For 100 planned cases, 80 scored cases, and 72 passes, coverage is 80% and
`pass_rate_bounds` runs from 72% to 92%. The interval accounts for the 20
unscored cases. Provide equally weighted pass/fail counts for this calculation.
Set either evidence flag to false when its value is unknown. Omit the passing
case count when unknown and the tool returns coverage and gaps alone.

The assessment depends on the supplied counts and flags. Check source evidence
and case selection before making an evaluation claim.

## Export an editable review (0.2.0)

Choose **Export evaluation coverage workbook** when someone else needs to
check a pass-rate target. Existing assessment nodes keep their original
outputs. Only the new node creates a file. It uses XlsxWriter in memory.

1. Map **Planned cases**, **Scored cases**, **Passing cases** and **Target in percent**.
   Use whole counts up to 100,000 and a target from 1 to 100. Enter 85 for 85%.
   Count one binary outcome per scored case on a fixed, equally weighted plan.
   If the pass count is unknown, use the assessment node instead.
2. Connect the tool’s **files** output to an Output node. Run the workflow and
   download the XLSX file. Review the counts and target before sharing.
3. Open the workbook in a spreadsheet application with automatic recalculation.
   Edit the blue cells. A recipient needs no Dify account to check the math,
   try a different target or save a revised copy. Keep the source evidence
   separately and verify it before relying on the result.

Try 100 planned, 80 scored, 72 passing and an 85% target. The observed pass
rate is 90%, while the full plan could finish between 72% and 92%. Enter 13
in **New passes to try** to reach 85% in the scenario. The decision stays
**Unresolved** because a scenario adds no evidence. Changing the target to
72 gives **Target met**, 92 gives **Unresolved** and 93 gives **Target missed**.

The workbook contains formulas and two optional reference links. It needs no
macros or external data. Dify may retain inputs, outputs and generated files.

[Source](https://github.com/hermes-labs-ai/.github/tree/main/examples/evidence-review-dify) · [Privacy](PRIVACY.md) ·
[Hermes Labs support](mailto:roli@hermes-labs.ai)
