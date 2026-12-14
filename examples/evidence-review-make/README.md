# Check evaluation coverage in Make

Use this Make scenario to check whether missing cases could change an
evaluation decision. It sends aggregate counts and evidence flags over HTTPS
to the read-only Evidence Review tool. The scenario needs no model account,
API key, or schedule.

[Open the template in Make](https://www.make.com/en/integration/25879-check-an-ai-evaluation-pass-rate-with-missing-cases?templatePublicId=25879),
choose **Create new scenario from template**, and sign in to continue.

## Import the blueprint JSON

1. [Download the blueprint JSON](https://raw.githubusercontent.com/hermes-labs-ai/.github/main/examples/evidence-review-make/evidence-review-make.blueprint.json)
   and save it as a JSON file.
2. In Make, create a new scenario. In Scenario Builder, open **More** (the
   three dots), choose **Import blueprint**, select the saved file, and
   confirm the import. See [Make's blueprint instructions](https://help.make.com/blueprints).

## Run the example

Choose **Run once**. Open the output of the last module, **Set variable**,
and inspect `evidence_review`. The sample has 100 planned cases, 80 scored,
and 72 passed. Expect coverage of **0.8**, **20** missing cases, and pass-rate
bounds of **0.72 to 0.92** across all planned cases.

For your own evaluation, edit the first module's JSON request body. Use
equally weighted pass/fail cases for the bounds. Set both
`independent_source_available` and `failures_inspected` using the evidence
you have, with `false` for an unknown flag. Keep case records, private logs,
prompts, and credentials local. The result depends on the counts and flags
you provide.

[Worked coverage example](https://hermes-labs.ai/services#evidence-review-mcp)
