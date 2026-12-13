# Evidence Review for OpenClaw

Check how much of an AI evaluation actually ran before relying on its reported
pass rate. This bundle connects OpenClaw to the same read-only Evidence Review
MCP service published by [Hermes Labs](https://hermes-labs.ai/services#evidence-review-mcp).
Tested with OpenClaw 2026.12.10. The bundle needs access to `https://hermes-labs.ai/api/mcp`.
No sign-in, API key, or local runner is required.

```bash
openclaw plugins install clawhub:@hermes-labs-ai/evidence-review
openclaw plugins inspect evidence-review
```

Start a new embedded agent session using the coding or messaging tool profile
and try this synthetic example.

> Use Evidence Review to check coverage for 100 planned cases, 80 observed
> results, and 72 observed passes. There is no independent evidence source, and
> individual failures were not inspected. Report the possible overall pass rate.

Coverage is 80%, and the possible pass rate across all 100 cases is 72–92%.
The tool reports the missing cases and evidence gaps.

The four read-only tools accept only counts, yes/no answers, and fixed
categories. Keep prompts, logs, and case records out of tool calls. The
bundle uses a single HTTPS connection and contains no local code, hooks, or
automatic actions. It is distributed under the included MIT license.

[Evidence Review plugin source](https://github.com/hermes-labs-ai/.github/tree/99af162a789ebb4adc2d000cbaf92181016b9eea/plugins/evidence-review)
