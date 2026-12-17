# Check evaluation coverage with Postman

Run one saved MCP request to check how missing cases could affect the pass
rate of an AI evaluation. The read-only Evidence Review tool receives only
aggregate case counts and evidence flags.

[Try two ways to settle the same 85% target](../evaluation-threshold/).

Install the [Postman CLI](https://learning.postman.com/docs/postman-cli/postman-cli-installation/).
This example was tested with 1.99.0 and needs no Postman sign-in or API key.
Run the collection from the repository root.

```sh
postman collection run examples/evidence-review-postman/postman/collections/evidence-review --no-report-events
```

The sample has 100 planned cases, 80 scored, and 72 passed. Expect
**80% coverage**, **20 missing cases**, and a full-plan pass rate of
**72% to 92%**. The interval spans 85%, so the scored results alone leave that
threshold unresolved. To save the result locally, add `--output ./postman-run`
to the command and open `response.body.result.structuredContent` in the
generated `*.collection-run-executions.yaml` file.

For your own evaluation, edit the inputs in the
[saved request](postman/collections/evidence-review/check-evaluation-pass-rate-bounds.request.yaml).
Use equally weighted pass/fail cases. Set
`independent_source_available` and `failures_inspected` to match the evidence
you have. Use `false` when a flag is unknown. Keep prompts, private logs,
credentials, and case records local. The result depends on the supplied
counts and flags.

[Worked coverage example](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md#first-useful-check)
