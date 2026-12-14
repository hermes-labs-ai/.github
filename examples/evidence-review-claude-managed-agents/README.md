# Check a pass-rate target with Claude Managed Agents

A report says 90% passed. It scored 80 of 100 planned cases and 72 passed.
Can you claim the full evaluation met an 85% threshold?

**Unresolved.** If all 20 missing cases failed, 72% passed. If all passed,
92% passed. You need 13 more passes to reach 85%. Inspect the missing
outcomes and the eight recorded failures before relying on the report.

## Check the arithmetic without a model

Download [sample.json](sample.json) and run this command from the same directory.
It sends three synthetic counts and two flags to the public Hermes Labs
[Evidence Review server](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).
No account or API key is needed for this step.

```sh
curl -fsS --max-time 15 https://hermes-labs.ai/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data-binary @sample.json
```

Look for `result.structuredContent` on the `data:` line. Expect `coverage` of
0.8, `missing_cases` of 20 and `pass_rate_bounds` from 0.72 to 0.92.
These bounds assume one equally weighted binary outcome per planned case.
The server cannot verify the inputs or estimate which outcomes are likely.

## Create the agent in an Anthropic workspace

This optional step needs an authenticated [Anthropic CLI](https://github.com/anthropics/anthropic-cli)
and access to Claude Managed Agents (beta). Running sessions incurs Anthropic
charges. Review [agent.json](agent.json) and confirm your workspace supports
the listed model. Each invocation creates a new agent, so save the returned ID.

```sh
ant beta:agents create --beta managed-agents-2026-04-01 < agent.json
```

1. [Start a session](https://platform.claude.com/docs/en/managed-agents/sessions)
   with that ID in your existing environment. For limited networking, include
   `hermes-labs.ai` in the allowed hosts. This public [MCP connection](https://platform.claude.com/docs/en/managed-agents/mcp-connector)
   needs no vault credentials.
2. Send this synthetic prompt to the agent.

   > We have an independent roster of 100 equally weighted binary cases.
   > We scored 80 once each and 72 passed. We have not inspected failures.
   > Did at least 85% of the full roster pass?

3. The configuration enables only `assess_evidence_coverage` and requires
   confirmation on every call. In a client that handles tool confirmations,
   compare the proposed inputs with `sample.json` before approving.
   Decline unexpected calls. Keep logs, identifiers, credentials and case
   text out of both the prompt and tool arguments.
4. Check the tool result against the direct call above. The agent should
   distinguish the observed 90% from the unresolved target. If the call
   fails or you decline it, treat the check as incomplete.

End the session when finished. To retire the example agent, set `AGENT_ID`
to the ID returned at creation and run

```sh
ant beta:agents archive --agent-id "${AGENT_ID:?set the example agent ID}" --beta managed-agents-2026-04-01
```

If a real report omits cases and you need help tracing where they went,
[see the paid review scope](https://hermes-labs.ai/services#evidence-review-mcp).
Running this example neither submits a brief nor places an order.
