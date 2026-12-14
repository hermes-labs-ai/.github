# hermes-labs-ai/.github

This is the organization-level meta repository for [Hermes Labs](https://hermes-labs.ai).
It holds the public profile that renders at
[github.com/hermes-labs-ai](https://github.com/hermes-labs-ai), the shared community-health
defaults for the organization, and the checks that keep its open-source tool and research links
aligned with their public sources.

- **Org profile (the public landing page):** [`profile/README.md`](./profile/README.md)
- Hermes Labs is an agentic infrastructure company building the reliability layer for autonomous systems.

Edit `profile/README.md` to change what visitors see on the organization page.

**Try Evidence Review.** Check how missing results affect a pass rate with [Claude Managed Agents](examples/evidence-review-claude-managed-agents/) or [install Evidence Review from the Dify Marketplace](https://marketplace.dify.ai/plugin/roli-lpci/evidence_review) and follow the [Dify tool guide](examples/evidence-review-dify/). [Try the 85% target example](examples/dify-pass-target/) with sample counts. Use four readiness fields to [check a Hermes Labs brief in n8n](examples/evidence-review-n8n/) or [suggest next steps by role in Activepieces](examples/evidence-review-activepieces/).

## Shared defaults

GitHub applies these to every repository in the organization that does not publish its own
version of the file.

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

[Support](SUPPORT.md) · [Hermes Labs privacy statement](https://hermes-labs.ai/privacy)

## T3 Code MCP setup

In [T3 Code](https://t3.codes/docs/tools), open **Settings → Tools**, add a URL server named `evidence-review` at `https://hermes-labs.ai/api/mcp`, and start a new Codex thread to try **First useful check** in the [Evidence Review guide](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).

## Gemini CLI extension

The repository root is also a [Gemini CLI extension](https://geminicli.com/docs/extensions/).
[`gemini-extension.json`](gemini-extension.json) connects Gemini CLI to the endpoint in the
Registry listing and exposes only its four read-only tools: `get_evidence_review`,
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
installing. To remove the extension, run `qwen extensions uninstall hermes-evidence-review`.

## Kimi Code plugin

In [Kimi Code](https://moonshotai.github.io/kimi-code/), install the native plugin and reload the session.

```text
/plugins install https://github.com/hermes-labs-ai/.github
/reload
/plugins info hermes-evidence-review
```

The plugin declares one read-only HTTPS MCP server and requires no API key for that server.
Use the [worked coverage example](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md#first-useful-check)
to see how 20 missing cases can change a reported evaluation. Send only counts and flags.
To remove the plugin, run `/plugins remove hermes-evidence-review` and reload.
