# Hermes Labs Evidence Review

Check how many evaluation cases were scored and how missing results change the possible pass rate. The extension connects your editor to the same hosted Evidence Review server used by the [Hermes Labs agent plugin](https://github.com/hermes-labs-ai/plugins#evidence-review-in-vs-code).

## Start with a sample evaluation

1. Use VS Code 1.101 or a compatible editor with MCP server support. Installing the extension makes the server available to your editor. The editor can start it automatically when you use chat. To start it manually, open **MCP: List Servers** from the command palette, select **evidence-review**, and choose **Start Server**.
2. In an MCP-enabled agent session, ask Evidence Review to assess 25 expected evaluation cases, 20 scored cases, and 18 passes. Set independent source available to yes and failures inspected to no.
3. The tool should report 80% coverage, five missing cases, and a possible pass rate of 72–92%. Review the coverage gaps before using the headline pass rate.

The Streamable HTTP server at `https://hermes-labs.ai/api/mcp` provides four read-only tools.

- `assess_evidence_coverage`
- `check_evidence_review_brief`
- `get_evidence_review`
- `suggest_evidence_review_scope`

## Data and compatibility

Your editor connects to Hermes Labs when it starts the server and sends the fields you provide when it uses a tool. Use counts, yes/no flags, and fixed categories. Keep case records, transcripts, and personal data in your own environment. Chat and model availability depend on your editor. [Service documentation](https://hermes-labs.ai/services#evidence-review-mcp) · [Privacy policy](https://hermes-labs.ai/privacy)

MIT licensed. [Source](https://github.com/hermes-labs-ai/.github/tree/main/plugins/evidence-review-vscode)
