# Prepare an incident handoff in Activepieces

An invoice assistant marked a failed export as complete. The team knows what
should have happened, but the on-call engineer has yet to describe the failure
or locate a shareable example. Run this checklist to see who needs to do what
before handing the incident to a reviewer.

1. [Download the flow JSON](https://raw.githubusercontent.com/hermes-labs-ai/.github/main/examples/evidence-review-activepieces/incident-handoff.json).
   In Activepieces, import it into a **new** flow. Review the three Code steps.
   The flow uses a manual trigger and needs a runtime with `fetch`,
   `AbortSignal.timeout` and outbound HTTPS access to `hermes-labs.ai`.
2. Run the example manually. Open the final step's output. Expect
   `details_needed` and two tasks. The incident lead describes what happened.
   The record owner finds a reproduction or failing record.
3. In **Validate the four readiness flags**, set
   `observed_behavior_described` to `yes` and `evidence` to `restricted`.
   Run again. Only the record owner should have a task, to prepare a redacted
   example they have permission to share.
4. Try `shareable_reproduction` instead. With all three answers set to
   `yes`, expect `checklist_ready`. The incident lead still needs to check
   permission and review the draft. No message or ticket is sent.

## If an earlier import stops at the second step

The original download at `d4784f16` can import successfully and still fail
when it sends the checklist. Download the current JSON above and import it
into a new flow. If you have customized the flow, keep your copy and set the
second step's `request` to `{{step_1['output']}}` and the final step's `body`
to `{{step_2['output']['body']}}`. Schema 22 stores each result under `output`.

On a new self-hosted instance, wait for the manual trigger to appear in
the catalog before testing. The [Community Edition check](https://github.com/hermes-labs-ai/.github/actions/workflows/activepieces-ce.yml)
imports the flow into a disposable instance and reads the saved test results.

## Inputs and boundaries

Use only `yes` or `no` for `system_identified`, `expected_behavior_described`
and `observed_behavior_described`. Choose `none`, `restricted`,
`shareable_reproduction` or `shareable_failing_record` for `evidence`.
Never paste incident text, credentials or logs. Activepieces can retain inputs
and run history, even when validation fails.

The second step calls the free, read-only
[Evidence Review](../../plugins/evidence-review/) tool
`check_evidence_review_brief` at `https://hermes-labs.ai/api/mcp` without
sign-in. It sends three booleans and one evidence category in a fixed MCP
request. The final step suggests owners inside Activepieces. If the service
is unavailable or returns an unusable checklist, stop and retry later.

Readiness describes the answers you supplied. It establishes neither the
cause of the failure nor permission to share records. For outside review,
[prepare a written brief](https://hermes-labs.ai/?lead_origin=services#written-brief)
separately. Both parties agree on scope and terms before paid work starts.
