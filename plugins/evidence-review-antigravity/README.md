# Hermes Labs Evidence Review

Connect Google Antigravity to the public Evidence Review MCP service to check
evaluation coverage, bound a pass rate when some cases are missing, or prepare
an AI reliability review brief. The four tools are read-only. Evidence Review
requires no account or API key.

[Try the example in your browser](https://hermes-labs.ai/evidence-review) before installing. Of 100 equally weighted pass/fail cases, 80 were scored and 72 passed. To reach 85%, at least 13 of the 20 unscored cases must pass. This local preview does not call the plugin.

## Install from source

With the [Antigravity CLI](https://antigravity.google/docs/cli/getting-started/)
available, run:

```sh
git clone https://github.com/hermes-labs-ai/.github.git evidence-review-source
cd evidence-review-source
agy plugin install ./plugins/evidence-review-antigravity
agy plugin list
```

This installs from the Hermes Labs repository. It is not a Google Marketplace listing.

**Coming from Gemini CLI?** `agy plugin import gemini` converts every Gemini extension
you have installed. With Antigravity CLI 1.6.4, the imported Evidence Review connection
lost its four-tool limit. The package above keeps that limit in its configuration.
Choose one route so the same server is not added twice.

Open a new Antigravity session and try the plugin’s starter prompt. With
100 planned cases, 80 scored, and 72 passes, the full-set pass rate could
range from 72% to 92%. Confirm the evaluation case list and inspect failures
before making a release decision.

## Approvals

Antigravity [asks before an MCP call](https://antigravity.google/docs/permissions/?tab=cli)
that no permission rule covers. Your execution mode can change that. Headless runs
(`agy -p`) cannot ask. Google says a call that needs approval is
[denied while the run continues and exits 0](https://antigravity.google/docs/cli/headless/#permissions-in-headless-mode),
so look for the tool result before relying on the answer.

## What the connection sends

Antigravity connects to `https://hermes-labs.ai/api/mcp`. When choosing to call
a tool, share only aggregate counts, readiness flags, and the categories
defined by its input schema. See the
[Evidence Review tools and examples](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md)
for details. For help, email [Hermes Labs support](mailto:roli@hermes-labs.ai).
