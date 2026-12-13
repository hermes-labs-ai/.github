# Evidence Review for Claude Code

Use four read-only tools to check evaluation coverage, examine a worked example, check brief readiness, or identify a matching paid Diagnosis or Engineering review. The plugin connects to `https://hermes-labs.ai/api/mcp`. It cannot place orders or send a brief.

## Try it

Ask “Of 100 planned pass/fail cases, 80 were scored and 72 passed. We have an independent case list and inspected failures. What pass rates are possible across all planned cases?”

The observed pass rate is 90%. Across the whole plan, the pass rate is between 72% and 92%, depending on the 20 missing results. Supply `observed_passes` only for equally weighted pass/fail cases. Omit it when unknown.

## Install

```sh
claude plugin marketplace add hermes-labs-ai/plugins
claude plugin install evidence-review@hermes-labs
```

## Data handling

Send only counts, flags and fixed categories. Keep prompts, transcripts, traces, logs, raw evidence, personal information and credentials out of tool arguments. The application computes responses without writing inputs to a database. The hosting provider maintains [runtime logs](https://vercel.com/docs/logs/runtime) for 30 days under the current plan. This is a hosted service and requires network access.

[Tool documentation](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md) · [Site privacy policy](https://hermes-labs.ai/privacy) · [Support](https://github.com/hermes-labs-ai/.github/blob/main/SUPPORT.md)
