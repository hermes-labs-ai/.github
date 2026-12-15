# Hermes Labs Evidence Review

Connect Google Antigravity to the public Evidence Review MCP service to check
evaluation coverage, bound a pass rate when some cases are missing, or prepare
an AI reliability review brief. The four tools are read-only. Evidence Review
requires no account or API key.

## Install from source

With the [Antigravity CLI](https://antigravity.google/docs/cli/getting-started/)
available, run:

```sh
git clone https://github.com/hermes-labs-ai/.github.git evidence-review-source
cd evidence-review-source
agy plugin install ./plugins/evidence-review-antigravity
agy plugin list
```

Open a new Antigravity session and try the plugin’s starter prompt. With
100 planned cases, 80 scored, and 72 passes, the full-set pass rate could
range from 72% to 92%. Confirm the evaluation case list and inspect failures
before making a release decision.

## What the connection sends

Antigravity connects to `https://hermes-labs.ai/api/mcp`. When choosing to call
a tool, share only aggregate counts, readiness flags, and the categories
defined by its input schema. See the
[Evidence Review tools and examples](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md)
for details. For help, email [Hermes Labs support](mailto:roli@hermes-labs.ai).
