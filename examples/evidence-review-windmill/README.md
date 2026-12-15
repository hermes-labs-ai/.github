# Check an evaluation release target in Windmill

Use a Windmill script step to check whether missing evaluation cases could
change a pass-rate decision. The calculation runs in your workspace using
aggregate counts. If your workspace retains job history, it may retain those
counts.

## Add the script

1. In your Windmill workspace, choose **New → Script** and select **Bun**.
2. Paste [check-pass-target.ts](check-pass-target.ts) into the editor. Windmill
   creates fields from the four arguments of `main`.
3. Preview with **100** planned cases, **80** scored, **72** passing, and an
   **85** percent target. Deploy the script if you want to reuse it in a flow.

Expect `unresolved`, coverage of **0.8**, and a full-set pass-rate range from
**72% to 92%**. At least **13** of the 20 missing cases must pass to reach 85%.
If the target is 72%, the known passes already meet it. If the target is 93%,
even the best case misses it.

Use one equally weighted pass/fail result per planned case. Enter whole counts
of up to 100,000 cases and a whole target from 1 to 100. The result describes
what the counts establish. Inspect missing and failed cases before a release
decision.

[See what to include in an evaluation review brief](https://hermes-labs.ai/services#evidence-review-mcp).
