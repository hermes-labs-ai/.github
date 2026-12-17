# Can this evaluation reach 85%?

A team needs at least 85 passes out of 100 planned cases. So far, 72 of
80 scored cases passed. That looks like 90%, but the 20 missing results
could put the final rate anywhere from 72% to 92%.

Try the first row, then pick **one** of the other rows. Both start from
the same initial report and recover 15 of its missing results.

| Report | Scored | Passed | Missing | Possible final rate | At least 85%? |
| --- | ---: | ---: | ---: | ---: | --- |
| Initial | 80 | 72 | 20 | 72–92% | Unresolved |
| Recover 13 passes and 2 failures | 95 | 85 | 5 | 85–90% | Met |
| Recover 7 passes and 8 failures | 95 | 79 | 5 | 79–84% | Missed |

In the second row, even five more failures leave the team at 85%. In the
third, five more passes only get it to 84%. In either case, the team
still needs to understand why those five results were missing.

## Try it in n8n

1. Save the [threshold workflow](../evidence-review-n8n/threshold-review.json)
   as JSON. Import it into a new workflow with the built-in MCP Client.
   Leave it inactive.
2. Choose **Execute workflow**. Open **Manual review card** to see the
   unresolved result and next step. The card stays in the run output.
3. In **Evaluation counts**, keep `expected_cases` at 100 and
   `target_percent` at 85. Replace `observed_cases` and
   `observed_passes` with the scored and passed counts from either
   recovery row. Run again and open **Report resolved threshold**.

The workflow compares whole counts locally. It accepts integer targets
from 0 to 100 inclusive. With the initial counts, try 72 (met), 92
(unresolved), 93 (missed) and 110 (invalid target, manual review).
An unresolved result prompts a review. No branch sends a message,
assigns work or releases software.

## Try it in Postman

Run the [three saved requests](../evidence-review-postman/postman/collections/coverage/)
from the repository root with the Postman CLI.

```sh
postman collection run examples/evidence-review-postman/postman/collections/coverage --no-report-events --output ./threshold-run
```

Open the executions YAML in the output directory. Compare each named
request's `response.body.result.structuredContent.pass_rate_bounds`
with 0.85. A minimum of 0.85 or higher meets the target. A maximum
below 0.85 misses it. Otherwise the decision is open. This comparison
is manual in Postman.

## Before using your own numbers

Both examples send three counts and two evidence flags to the public
[Evidence Review MCP server](https://hermes-labs.ai/agentic/hermes-evidence-review/README.md).
Keep prompts, credentials, traces and individual records local. Use a
known plan of 1 to 100,000 equally weighted pass/fail cases, one result
per case. Resolve retries before counting. Set the flags to reflect the
evidence available, using false if unknown. The server cannot verify
the roster, the flags or the quality of the evidence.

The default workflow ran through the n8n 2.49.9 CLI on Node 24.21.0.
The request examples ran with Postman CLI 1.99.0. We tested the
additional target values directly in the decision code. We did not
test n8n Cloud, editor import or a hosted Postman workspace.
