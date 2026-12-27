# Evidence Review plugin

Connects Claude Code, GitHub Copilot CLI, Codex, or Factory Droid to the read-only Hermes Labs
Evidence Review MCP at `https://hermes-labs.ai/api/mcp`. It adds one
remote MCP server and nothing else: no skills, hooks, commands, agents or local
processes.

To check the endpoint, compare `name`, `version` and `remotes` in two places. The
[MCP Registry listing](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.hermes-labs-ai%2Fevidence-review/versions/latest)
is the public record. The [source manifest](https://github.com/hermes-labs-ai/.github/blob/main/registry/evidence-review/server.json)
is what this repository declares, and it can be ahead of the listing.

The server provides four read-only tools:

- `assess_evidence_coverage` checks supplied case counts for coverage gaps. For equally weighted pass/fail cases, include `observed_passes` to see the lowest and highest possible pass rates across all planned cases. Omit it when unknown.
- `get_evidence_review` shows a runnable AI reliability example;
- `check_evidence_review_brief` checks whether a written brief is ready;
- `suggest_evidence_review_scope` finds the matching Diagnosis or Engineering scope.

For incident handoffs, [try the Activepieces checklist](../../examples/evidence-review-activepieces/)
to see who should fill in missing details before a review.

## Install

### Claude Code

Choose one setup. For regular use, install from the Anthropic plugin directory.

```bash
claude plugin install evidence-review@anthropic-plugin-directory
```

For occasional checks, you can [connect only when a specialist runs](#on-demand-coverage-checks-in-claude-code) instead. If you prefer the [Hermes Labs catalog](https://github.com/hermes-labs-ai/plugins), use these two commands in place of the directory install.

```bash
claude plugin marketplace add hermes-labs-ai/plugins
claude plugin install evidence-review@hermes-labs
```

After installing, start a fresh session. [Verify the tool call](https://github.com/hermes-labs-ai/.github#verify-the-connection) even if Claude gets the arithmetic right.

### GitHub Copilot CLI

```bash
copilot plugin marketplace add hermes-labs-ai/plugins
copilot plugin install evidence-review@hermes-labs-copilot
```

### Codex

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

## On-demand coverage checks in Claude Code

If only one [specialist](https://code.claude.com/docs/en/sub-agents#scope-mcp-servers-to-a-subagent) needs Evidence Review, put the server in that agent’s file. Use this option in a project where the plugin and any other registration of this server are inactive. In a Claude Code 2.1.346 test with a local server, enabling both caused two tool list requests for one check. The parent fetched the list at startup and the specialist fetched it again when the parent delegated the task.

Save the following as `.claude/agents/coverage-auditor.md` in a trusted project.

```markdown
---
name: coverage-auditor
description: Use when asked to check how missing evaluation cases could change a pass rate.
tools: mcp__review__assess_evidence_coverage
mcpServers:
  - review:
      type: http
      url: https://hermes-labs.ai/api/mcp
---

Call assess_evidence_coverage with the supplied counts and flags.
Ask for missing required inputs. Leave observed_passes out if unknown.
Report missing_cases and the returned pass rate bounds, if present.
If the tool fails, say so. Keep raw cases and transcripts out of the call.
```

Start a fresh session and try this example.

> Use the coverage-auditor agent. Of 100 planned cases, 80 were scored and 72 passed. An independent source is available. We haven’t inspected failures. What pass rates are possible across all 100 cases?

Look for a completed `assess_evidence_coverage` call in the agent’s activity. The result should show 20 missing cases and bounds of 72% to 92%. The tool checks the arithmetic using your counts. It cannot verify the evidence behind them.
