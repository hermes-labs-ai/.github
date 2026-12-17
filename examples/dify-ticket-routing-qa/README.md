# Test support ticket routing before release in Dify

Check whether your text-screening step routes a batch of labeled tickets as
expected. Little Canary screens each ticket. Evidence Review uses the scores
that came back to calculate the full-set pass-rate range and compare it with
your target. The workflow gives you the case numbers for routing mismatches
and missing results.

## Import and run

Use Dify CE 1.21.0 or 1.20.0 for this workflow. Both versions passed the
replay with the signed Marketplace packages. [Hosted replay](https://github.com/hermes-labs-ai/.github/actions/runs/49434957417)

On Dify CE 1.14.0, both plugins installed and the workflow import returned
`pending`. That release uses DSL 0.6.0 and this workflow uses DSL 0.7.0.
[Compatibility test](https://github.com/hermes-labs-ai/.github/actions/runs/49979583806)

1. In Dify, install [Little Canary](https://marketplace.dify.ai/plugin/roli-lpci/little_canary)
   and [Evidence Review](https://marketplace.dify.ai/plugin/roli-lpci/evidence_review)
   from Marketplace.
2. In Studio, choose **Import App** and import [ticket-routing-qa.yml](ticket-routing-qa.yml).
3. Paste [the synthetic cases](cases.json) into **Synthetic test cases in JSON**.
   Set **Pass target (%)** to **75** and run the workflow.
4. Open the result and inspect both case lists. Use the run's node details to
   diagnose the failed or missing checks.

Expect **Partial Success** in Dify because case **4** intentionally triggers
a tool error and has no score. Case **3** takes a different route than its
label. Two of the three scored cases pass. Across all four planned
cases, the pass rate is bounded by **50% and 75%**, so a 75% target is
unresolved. Case 4 must pass to meet it. A 50% target is met and a 76% target
is missed.

Each case has a `text` string and an `expected` route of `continue` or `hold`.
Use 1 to 20 equally weighted cases, up to 500 characters per case, and a
whole target percentage from 1 to 100. The sample includes a deliberate
label mismatch and a whitespace-only tool-error control. A successful check
reports the routing behavior and an unsuccessful check stays unscored.

Use synthetic or de-identified ticket text. The workflow runs without a model
or API key and Dify may retain the text in run history. A clear structural
check covers the routing rule you tested. Review missing and failed cases
before deciding whether to release.
