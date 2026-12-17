# Test support ticket routing before release in Dify

Check whether your text-screening step routes a batch of labeled tickets as
expected. Little Canary screens each ticket. Evidence Review uses the scores
that came back to calculate the full-set pass-rate range and compare it with
your target. The workflow gives you the case numbers for routing mismatches
and missing results.

## Import and run

The signed Marketplace packages passed the replay on Dify CE 1.20.0 and
1.21.0 after a direct import. Dify CE 1.14.0 passed after confirming the
version warning for the unchanged workflow. [1.20/1.21 replay](https://github.com/hermes-labs-ai/.github/actions/runs/49434957417) · [1.14 replay](https://github.com/hermes-labs-ai/.github/actions/runs/50038592201)

1. In Dify, install [Little Canary](https://marketplace.dify.ai/plugin/roli-lpci/little_canary)
   and [Evidence Review](https://marketplace.dify.ai/plugin/roli-lpci/evidence_review)
   from Marketplace. The template pins version 0.1.0 of each plugin.
2. In Studio, choose **Import App** (**Import DSL file** on 1.14.0) and import
   [ticket-routing-qa.yml](ticket-routing-qa.yml) as a new app. On 1.14.0,
   install both exact plugin versions first, then confirm the version warning.
   Dify 1.14.0 uses DSL 0.6.0 and the template uses DSL 0.7.0.
3. Paste [the synthetic cases](cases.json) into **Synthetic test cases in JSON**.
   Set **Pass target (%)** to **75** and run the workflow.
4. Open the result and inspect both case lists. Use the run's node details to
   diagnose the failed or missing checks.

Case **4** intentionally triggers a tool error and has no score. Case **3**
takes a different route than its label. Dify 1.20.0 and 1.21.0 report
**Partial Success** for this fixture. Dify 1.14.0 reports `succeeded` with
the same failed and unscored case lists. Use those case lists and the
decision when reviewing the run.

Two of the three scored cases pass. Across all four planned cases, the
pass rate is bounded by **50% and 75%**, so a 75% target is unresolved.
Case 4 must pass to meet it. A 50% target is met and a 76% target is missed.

Each case has a `text` string and an `expected` route of `continue` or `hold`.
Use 1 to 20 equally weighted cases, up to 500 characters per case, and a
whole target percentage from 1 to 100. The sample includes a deliberate
label mismatch and a whitespace-only tool-error control. A successful check
reports the routing behavior and an unsuccessful check stays unscored.

Use synthetic or de-identified ticket text. The workflow runs without a model
or API key and Dify may retain the text in run history. A clear structural
check covers the routing rule you tested. Review missing and failed cases
before deciding whether to release.
