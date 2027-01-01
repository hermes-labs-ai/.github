# Hermes Labs

[Organization profile](profile/README.md) · [Shared GitHub defaults](#shared-defaults) · [Research](https://hermes-labs.ai/research) · [Herdr replays](#herdr-replays)

## Evidence Review

**Does a 90% pass rate clear an 85% release threshold?** If 72 of 80 scored cases passed but the plan called for 100, the missing results could change the decision.

[Try the example in a spreadsheet (XLSX)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.xlsx) or [preview the worksheet (PDF)](https://github.com/hermes-labs-ai/.github/releases/download/evidence-review-dify-v0.2.0/coverage.pdf). Enter **13** in **New passes to try**. The scenario reaches 85%. The actual decision stays unresolved because the scenario adds no scores.

**Make a workbook from your own counts.** [Import the Dify workflow](examples/dify-pass-target/#export-a-workbook) to generate an editable spreadsheet. The reviewer can check the math and save a revised copy without a Dify account.

**Using Codex?** [Check the 85% target without MCP](examples/six-skills/). Try one skill or install all six.

### Choose your client

| Route | Client | Before a tool runs |
| --- | --- | --- |
| Hosted MCP server | [Gemini CLI](#gemini-cli-extension)<br>[Google Antigravity](plugins/evidence-review-antigravity/)<br>[Kimi Code](#kimi-code-plugin) | The client asks you by default. |
| Hosted MCP server | [Claude Code](plugins/evidence-review/#claude-code)<br>[Codex](plugins/evidence-review/#codex)<br>[GitHub Copilot CLI](plugins/evidence-review/#github-copilot-cli)<br>[Factory Droid](plugins/evidence-review/#factory-droid)<br>[Qwen Code](#qwen-code-extension)<br>[Kiro](#kiro-mcp-setup)<br>[T3 Code](#t3-code-mcp-setup)<br>[OpenClaw](plugins/evidence-review-openclaw/)<br>VS Code from the [Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=hermes-labs-ai.evidence-review), or VSCodium from [Open VSX](https://open-vsx.org/extension/hermes-labs-ai/evidence-review), then [start the server](plugins/evidence-review-vscode/#start-with-a-sample-evaluation) | Your client's approval settings decide. |
| Offline skill | [Codex without MCP](examples/six-skills/) | No MCP call to approve. |

The hosted routes connect to `https://hermes-labs.ai/api/mcp` and need no API key for that server. Installing the skill requires a network connection. In a project without the server, Codex uses the skill instructions and its own model provider to work from your counts.

For other clients, see the [setup guide](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).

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

| Your setup | Route |
| --- | --- |
| Gemini CLI with a Gemini Code Assist Standard or Enterprise license, or a paid API key | Install the extension below. |
| New to Google's agent tools, or moved off Gemini CLI | Use the [Antigravity package](plugins/evidence-review-antigravity/). |

Google [set June 18, 2026](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/)
as the end of Gemini CLI access for AI Pro, AI Ultra and free Code Assist accounts. Both routes
install from this repository.

The repository root is also a [Gemini CLI extension](https://geminicli.com/docs/extensions/).
[`gemini-extension.json`](gemini-extension.json) connects Gemini CLI to
`https://hermes-labs.ai/api/mcp` and exposes only its four read-only tools: `get_evidence_review`,
`check_evidence_review_brief`, `suggest_evidence_review_scope`, and `assess_evidence_coverage`. The extension runs no
local command and adds no hooks or context file.

```bash
gemini extensions install https://github.com/hermes-labs-ai/.github
gemini mcp list
```

Read the install prompt before you accept it. It names the endpoint and the four tools. In a new
folder, Gemini CLI first asks whether you trust the workspace. Answer `n` at the install prompt to
cancel with nothing installed.
`gemini mcp list` should show `evidence-review` as `Connected`. In a session, Gemini CLI
[asks for confirmation](https://geminicli.com/docs/tools/mcp-server/) before it runs MCP tools
by default. After connecting, [verify the tool call](#verify-the-connection).

**Headless runs** (`gemini -p`) cannot ask. With Gemini CLI 0.74.1, an
[untrusted folder](https://geminicli.com/docs/cli/trusted-folders/#headless-and-automated-environments)
stopped the run with exit code 55. In a trusted run with no policy rule, the tool was missing and the
run still exited 0, so check for the tool result as well as the exit code. To allow only the coverage
check in headless runs, save this [policy rule](https://geminicli.com/docs/reference/policy-engine/)
as `~/.gemini/policies/evidence-review.toml`. Its last line keeps interactive sessions out of the rule.

```toml
[[rule]]
mcpName = "evidence-review"
toolName = "assess_evidence_coverage"
decision = "allow"
priority = 200
interactive = false
```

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

### Why is it connected but my agent cannot see the tool?

| What you see | What it means | What to do |
| --- | --- | --- |
| Hermes Labs appears under **Sources** or **Discover**, but `qwen extensions list` says `No extensions installed.` | A source is a catalog to browse. Adding one installs nothing. | Run the direct install above. It needs no source. If you already installed Evidence Review from **Discover**, keep that copy instead. |
| `qwen mcp list` says `Connected`, but an open session says the tool was `not found` | The list command makes its own connection. A session opened before you installed from the shell does not pick it up. | Start a fresh session. |
| `/mcp` shows four tools, but the agent does not mention them | Qwen Code can load MCP tools on demand through its `tool_search` tool. | Name `assess_evidence_coverage` in your prompt. |
| `qwen -p` says the tool `requires user approval` | A headless run cannot ask you. | Use an interactive session, or allow this one tool with `--allowed-tools mcp__evidence-review__assess_evidence_coverage`. |

A connection is not a call. A completed call returns `"missing_cases":20` and
`"pass_rate_bounds":{"minimum":0.72,"maximum":0.92}` for the [example counts](#verify-the-connection).

We checked these cases on December 26, 2026 with Qwen Code 0.32.0 and clean profiles. The model's
replies were simulated by a local script. The installs, connections and tool results were real. This
does not show whether a particular model will choose the tool.

## Kimi Code plugin

In [Kimi Code](https://moonshotai.github.io/kimi-code/), install the native plugin and reload the session.

```text
/plugins install https://github.com/hermes-labs-ai/.github
/reload
/plugins info hermes-evidence-review
```

The plugin declares one read-only HTTPS MCP server and requires no API key for that server.
Kimi Code [asks before an MCP call](https://moonshotai.github.io/kimi-code/en/customization/mcp.html)
unless a permission rule or your approval mode allows it.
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

## Add a manual check to a repository

In a Hermes Labs repository, look under **Actions → New workflow** for an
[organization template](https://docs.github.com/en/actions/how-tos/reuse-automations/create-workflow-templates).
You can also copy one linked YAML file into `.github/workflows/`. Adjust paths
in both steps, commit it to the default branch, then select **Run workflow**.
Each copy runs only on request and uses read-only repository access.

| Check | Files to supply | How to read the job summary |
| --- | --- | --- |
| [Agent instructions](workflow-templates/instruction-check.yml) | `AGENTS.md` and `CLAUDE.md` | The LintLang job fails on REVIEW or FAIL, including opposite directives with matching wording. A clean scan can miss paraphrases. |
| [Evaluation coverage](workflow-templates/evaluation-coverage.yml) | A frozen `evals/planned.json` roster of IDs and epochs and a full, finalized Inspect AI `evals/run.json` export. Replace the template’s `grade` with your exact scorer key. | A missing score fails the check. A wrong answer with a score counts toward coverage. |
| [Saved search coverage](workflow-templates/search-coverage.yml) | SuperSearch receipts in `search/` named `baseline.json`, `previous.json` and `latest.json`, with a complete baseline and identical initial query text in each file. | Compare losses and recoveries. The check fails if the latest run is incomplete or dropped results. A provider can recover with zero matches. No new search runs. |

If a check fails without a summary, read the step log for input or setup errors.
Use synthetic or shareable files. Full Inspect exports can include prompts and
model outputs. Repository readers may see inputs, scan details, counts and hashes. The checks use a GitHub-hosted Linux runner and
download pinned actions. The first two also need package downloads from PyPI.
LintLang dependencies can change between installations. Private repositories
may use billed minutes. Review Actions permissions and usage limits before running.

## Links

- Website: https://hermes-labs.ai
- Open-source catalog: https://hermes-labs.ai/open-source
- Research: https://hermes-labs.ai/research

## MCP Registry

The [public registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.hermes-labs-ai%2Fevidence-review/versions/latest) shows what was published. The
[source manifest](registry/evidence-review/server.json) shows what this repository declares. A
merged manifest change stays unpublished until the workflow below runs, so compare `name`, `version`
and `remotes` in both. They point to the Services setup and public, read-only endpoint. The [MCP documentation](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md)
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
