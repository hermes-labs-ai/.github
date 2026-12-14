# Evidence Review plugin

Connects Claude Code, GitHub Copilot CLI, Codex, or Factory Droid to the read-only Hermes Labs
Evidence Review MCP at `https://hermes-labs.ai/api/mcp`, the same endpoint as the
[MCP Registry listing](../../registry/evidence-review/server.json). It adds one
remote MCP server and nothing else: no skills, hooks, commands, agents or local
processes.

The server provides four read-only tools:

- `assess_evidence_coverage` checks supplied case counts for coverage gaps. For equally weighted pass/fail cases, include `observed_passes` to see the lowest and highest possible pass rates across all planned cases. Omit it when unknown.
- `get_evidence_review` shows a runnable AI reliability example;
- `check_evidence_review_brief` checks whether a written brief is ready;
- `suggest_evidence_review_scope` finds the matching Diagnosis or Engineering scope.

For incident handoffs, [try the Activepieces checklist](../../examples/evidence-review-activepieces/)
to see who should fill in missing details before a review.

## Install

Install it from the [Hermes Labs plugin catalog](https://github.com/hermes-labs-ai/plugins).

Claude Code:

```bash
claude plugin marketplace add hermes-labs-ai/plugins
claude plugin install evidence-review@hermes-labs
```

GitHub Copilot CLI:

```bash
copilot plugin marketplace add hermes-labs-ai/plugins
copilot plugin install evidence-review@hermes-labs-copilot
```

Codex:

```bash
codex plugin marketplace add hermes-labs-ai/plugins
codex plugin add evidence-review@hermes-labs
```

### Factory Droid

```bash
droid plugin marketplace add hermes-labs-ai/plugins
droid plugin install evidence-review@plugins --scope user
droid mcp list
```

Droid uses the repository name `plugins` as its marketplace ID. Confirm
`evidence-review` is connected with four tools before opening a new session.

Each host reads its own manifest. Copilot CLI (`plugin.json`) and Codex
(`.codex-plugin/plugin.json`) also restrict the connection to the four tools
above. Claude Code (`.claude-plugin/plugin.json`) has no per-tool list in this
format, so it uses whatever the server offers, which is these four tools.

The tools accept only bounded counts, yes/no answers and fixed categories, such as whether the
expected behavior is described or what kind of evidence exists. They take no
free text. Keep prompts, transcripts and case records out of the tool call.

[Official MCP documentation](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md) includes setup and a worked coverage example.
