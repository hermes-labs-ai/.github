# Evidence Review brief check for n8n

This n8n workflow checks whether an AI reliability case is ready for a
[Hermes Labs Evidence Review](https://hermes-labs.ai/services#evidence-review-mcp)
brief. You set four readiness values and run the workflow by hand. It calls the
public, read-only Evidence Review MCP server and returns the missing details and
the written-brief link.

The workflow needs no credentials, API key, or AI model.

```text
When clicking 'Execute workflow' → Set readiness flags → Check brief readiness (MCP Client) → Summarize missing details
```

[Route an unresolved evaluation target to a local review card](../evaluation-threshold/).

## Import and run

1. Download [`evidence-review-brief-check.json`](https://raw.githubusercontent.com/hermes-labs-ai/.github/main/examples/evidence-review-n8n/evidence-review-brief-check.json).
2. In n8n, open a new workflow. Open the **⋯** menu at the top right of the
   canvas, then choose **Import** → **From file** and select the downloaded file.
   You can also copy the file's JSON and paste it onto an empty canvas.
3. Click **Execute workflow**.
4. Open **Summarize missing details** to read the output.

On a self-hosted instance you can use the n8n CLI instead:

```sh
n8n import:workflow --input=evidence-review-brief-check.json
n8n list:workflow            # prints <id>|<name>
n8n execute --id=<id>
```

The imported workflow is inactive. Its only trigger is the manual
**When clicking 'Execute workflow'** trigger, so it runs only when you start it.

## Output

The example values describe the system and the expected behavior, but not the
observed behavior or any evidence. This run used n8n 2.49.9:

```json
{
  "status": "details_needed",
  "missing_details": [
    "observed_behavior_described: Describe what actually happened.",
    "evidence: Find a reproduction or the nearest failing trace, log, or session record."
  ],
  "written_brief_url": "https://hermes-labs.ai/?lead_origin=services#written-brief",
  "scope": "Hermes Labs and the prospective buyer agree scope and terms before paid work begins."
}
```

When all three descriptions are `true` and `evidence` is `shareable_reproduction`,
`status` is `checklist_ready` and `missing_details` is empty.

## Change the values

Edit **Set readiness flags**:

| Field | Type | Meaning |
| --- | --- | --- |
| `system_identified` | boolean | The brief identifies one system and the affected workflow. |
| `expected_behavior_described` | boolean | The brief describes the expected behavior. |
| `observed_behavior_described` | boolean | The brief describes what was observed. |
| `evidence` | string | One of `shareable_reproduction`, `shareable_failing_record`, `restricted`, or `none`. |

## What the workflow sends

**Check brief readiness** is n8n's built-in **MCP Client** node. It connects to
`https://hermes-labs.ai/api/mcp` with **HTTP Streamable** transport and
**Authentication: None**. It sends only the four values above to the
`check_evidence_review_brief` tool, and the server rejects any other field.
Keep reproductions, traces, logs, and case details out of the workflow. The
tool reports which brief inputs are missing. It does not diagnose the failure or
assess the evidence.

## Tested

- n8n 2.49.9 installed from npm, with Node.js 24.21.0 on macOS, on 2026-12-08.
  The CLI imported this file into a fresh instance, and `n8n execute` ran it
  from the manual trigger with both outcomes shown above.
- Not tested: n8n Cloud, the n8n Docker image, other n8n versions, and
  importing through the editor.

## Related

- [Evidence Review MCP setup](https://hermes-labs.ai/services#evidence-review-mcp)
- [MCP Registry listing](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.hermes-labs-ai%2Fevidence-review/versions/latest)
- [n8n MCP Client node documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcpclient/)
