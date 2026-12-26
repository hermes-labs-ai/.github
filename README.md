# Hermes Labs

[Organization profile](profile/README.md) · [Shared GitHub defaults](#shared-defaults) · [Research](https://hermes-labs.ai/research) · [Herdr replays](#herdr-replays)

## Evidence Review

**Does a 90% pass rate clear an 85% release threshold?** If 72 of 80 scored cases passed but the plan called for 100, the missing results could change the decision.

[Try the example in a spreadsheet (XLSX)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.xlsx) or [preview the worksheet (PDF)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.pdf). Enter **13** in **New passes to try**. The scenario reaches 85%. The actual decision stays unresolved because the scenario adds no scores.

**Make a workbook from your own counts.** [Import the Dify workflow](examples/dify-pass-target/#export-a-workbook) to generate an editable spreadsheet. The reviewer can check the math and save a revised copy without a Dify account.

**Using Codex?** [Check the 85% target without MCP](examples/six-skills/). Try one skill or install all six.

Connect the read-only Evidence Review MCP server in [Kimi Code](#kimi-code-plugin), [Gemini CLI](#gemini-cli-extension), [Google Antigravity](plugins/evidence-review-antigravity/), [Qwen Code](#qwen-code-extension), [Claude Code](plugins/evidence-review/), [Kiro](#kiro-mcp-setup), [T3 Code](#t3-code-mcp-setup) or [OpenClaw](plugins/evidence-review-openclaw/). For other clients, see the [setup guide](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).

### Verify the connection

Paste this example into a connected session. For this check, the hosted tool receives only counts and flags. Keep logs, prompts and credentials out of the arguments.

> Use the Evidence Review tool assess_evidence_coverage. Of 100 planned pass/fail cases, 80 were scored and 72 passed. We have an independent case list and inspected failures. What pass rates are possible across all planned cases?

Look for a completed `assess_evidence_coverage` call in your client. A model can get the arithmetic right on its own. The result should include `missing_cases: 20` and pass-rate bounds of `0.72` and `0.92` (**72% to 92%** across the full plan).

With equal weights, at least **13 of the 20** unscored cases must pass to reach 85% (72 + 13 = 85). The tool cannot verify the supplied counts.

### Use it in a workflow

- [Check the threshold with Claude Managed Agents](examples/evidence-review-claude-managed-agents/) or [score a ticket triage workflow in Dify](examples/dify-pass-target/#score-a-ticket-triage-workflow).
- [Test a batch of ticket routes in Dify before release](examples/dify-ticket-routing-qa/).
- [Install Evidence Review from the Dify Marketplace](https://marketplace.dify.ai/plugin/roli-lpci/evidence_review) and follow the [Dify tool guide](examples/evidence-review-dify/).
- [Check a Hermes Labs brief in n8n](examples/evidence-review-n8n/) or [identify who can supply missing details in Activepieces](examples/evidence-review-activepieces/).
- [Check incident readiness in Node-RED](examples/evidence-review-node-red/) or [check evaluation coverage in Make](examples/evidence-review-make/).
- [Run the evaluation coverage request with the Postman CLI](examples/evidence-review-postman/) or [check an evaluation release target in Windmill](examples/evidence-review-windmill/).

## Herdr replays

- [Hermes Rubric JUnit policy replay](plugins/hermes-rubric-junit-herdr/) shows why a policy check can hold on partial coverage while the JUnit reporter succeeds.
- [Little Canary recorded replay](plugins/little-canary-herdr/) shows two saved screening decisions and the replay verification status.

## Gemini CLI extension

The repository root is also a [Gemini CLI extension](https://geminicli.com/docs/extensions/).
[`gemini-extension.json`](gemini-extension.json) connects Gemini CLI to
`https://hermes-labs.ai/api/mcp` and exposes only its four read-only tools: `get_evidence_review`,
`check_evidence_review_brief`, `suggest_evidence_review_scope`, and `assess_evidence_coverage`. The extension runs no
local command and adds no hooks or context file.

```bash
gemini extensions install https://github.com/hermes-labs-ai/.github
gemini mcp list
```

Read the install prompt before you accept it. It names the endpoint and the four tools.
`gemini mcp list` should show `evidence-review` as `Connected`. In a session, Gemini CLI
[asks for confirmation](https://geminicli.com/docs/tools/mcp-server/) before it runs MCP tools
by default. Headless runs (`gemini -p`) deny these tools unless a
[policy rule](https://geminicli.com/docs/reference/policy-engine/) allows them.
After connecting, [verify the tool call](#verify-the-connection).
To remove the extension, run `gemini extensions uninstall hermes-evidence-review`.

## Qwen Code extension

[Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/extension/introduction/) can
install the native [Evidence Review extension](qwen-extension.json) from this repository.
It uses the same four read-only tools over Streamable HTTP.

```bash
qwen extensions install https://github.com/hermes-labs-ai/.github
qwen mcp list
```

Review the endpoint in the install prompt before accepting. The MCP list should show
`evidence-review` as `Connected` over HTTP. Restart any open Qwen Code sessions after
installing, then [verify the tool call](#verify-the-connection).
To remove the extension, run `qwen extensions uninstall hermes-evidence-review`.

## Kimi Code plugin

In [Kimi Code](https://moonshotai.github.io/kimi-code/), install the native plugin and reload the session.

```text
/plugins install https://github.com/hermes-labs-ai/.github
/reload
/plugins info hermes-evidence-review
```

The plugin declares one read-only HTTPS MCP server and requires no API key for that server.
[Verify the tool call](#verify-the-connection) or use the [worked coverage example](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md#first-useful-check)
to see how 20 missing cases can change a reported evaluation. Send only counts and flags.
To remove the plugin, run `/plugins remove hermes-evidence-review` and reload.

## Shared defaults

This is the organization-level meta repository for [Hermes Labs](https://hermes-labs.ai).
It holds the public profile that renders at
[github.com/hermes-labs-ai](https://github.com/hermes-labs-ai), the shared community-health
defaults for the organization, and the checks that keep its open-source tool and research links
aligned with their public sources.

- **Org profile (the public landing page):** [`profile/README.md`](./profile/README.md)
- Hermes Labs is an independent AI research and agentic infrastructure company building the reliability layer for autonomous systems.

Edit `profile/README.md` to change what visitors see on the organization page.

This repository holds shared community guidelines, templates and reusable workflows.
Check each project for its own contribution and release instructions.

- [`SECURITY.md`](./SECURITY.md) — how to report a vulnerability privately
- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — contribution expectations
- [`README-ORIENTATION.md`](./README-ORIENTATION.md) — canonical product README orientation and company attribution
- [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) — Contributor Covenant 2.1
- [`SUPPORT.md`](./SUPPORT.md) — where questions, bugs, and commercial requests go
- [`.github/ISSUE_TEMPLATE/`](./.github/ISSUE_TEMPLATE) — bug and feature forms
- [`.github/PULL_REQUEST_TEMPLATE.md`](./.github/PULL_REQUEST_TEMPLATE.md)
- [`.github/copilot-instructions.md`](./.github/copilot-instructions.md) — default Copilot custom
  instructions; copy into a repository only if it needs one, not auto-inherited by GitHub
- [`.github/workflows/reusable-hermes-quality.yml`](./.github/workflows/reusable-hermes-quality.yml),
  [`.github/workflows/reusable-lintlang.yml`](./.github/workflows/reusable-lintlang.yml), and
  [`.github/workflows/reusable-python-release.yml`](./.github/workflows/reusable-python-release.yml) —
  `workflow_call` targets. Pin each call to a reviewed full commit SHA with
  `uses: hermes-labs-ai/.github/.github/workflows/<file>.yml@<commit-sha>`. The quality workflow
  executes `install-command` as shell code, so supply a fixed command authored in the calling
  workflow. It accepts `gate-runner` as a Python script path. The Python release workflow must
  run from the release tag push with `release-tag: ${{ github.ref_name }}`. It checks out
  `refs/tags/<tag>` and fails unless that tag still points at the triggering `github.sha`.

## Links

- Website: https://hermes-labs.ai
- Open-source catalog: https://hermes-labs.ai/open-source
- Research: https://hermes-labs.ai/research

## MCP Registry

The [Evidence Review listing metadata](registry/evidence-review/server.json)
points to the Services setup and public, read-only endpoint. The [MCP documentation](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md)
provides setup, a coverage example and maintenance history. The tools provide a runnable example,
check whether a brief is ready, and suggest a diagnosis or engineering scope.
The GitHub Actions workflow runs on demand from main. It checks the live tool
contract and verifies the Registry record for the manifest version.

Dispatch requires authorization to publish the listing under the
[Registry Terms of Service](https://github.com/modelcontextprotocol/registry/blob/v1.8.21/docs/modelcontextprotocol-io/terms-of-service.mdx),
including the CC0 dedication for the submitted metadata.

In [Zed](https://zed.dev/docs/ai/mcp), open **Settings → AI → MCP Servers**, choose **Add Server → Add Remote Server**, name it `evidence-review`, and enter `https://hermes-labs.ai/api/mcp`. The server requires no API key. Verify the connection with the example under **First useful check** in the [Evidence Review guide](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).

## Claude Managed Agents

[Check an 85% target with 20 results missing](examples/evidence-review-claude-managed-agents).
Run the synthetic case without a model or create a managed agent that requests
approval before sending counts and flags to Evidence Review.

## Kiro MCP setup

[Add Evidence Review to Kiro](https://kiro.dev/launch/mcp/add?name=Hermes%20Labs%20Evidence%20Review&config=%7B%22url%22%3A%22https%3A%2F%2Fhermes-labs.ai%2Fapi%2Fmcp%22%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)
and review the prefilled server configuration before installing. The public Streamable HTTP
endpoint requires no API key. The configuration leaves tool approval to Kiro.
After connecting, [verify the tool call](#verify-the-connection).

[Support](SUPPORT.md) · [Hermes Labs privacy statement](https://hermes-labs.ai/privacy)

## T3 Code MCP setup

In [T3 Code](https://t3.codes/docs/tools), open **Settings → Tools**, add a URL server named `evidence-review` at `https://hermes-labs.ai/api/mcp`, and start a new Codex thread. [Verify the tool call](#verify-the-connection) or try **First useful check** in the [Evidence Review guide](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).
