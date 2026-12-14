# Check incident readiness in Node-RED

Decide who should fill in missing details before handing off an automation incident. This example uses stock Node-RED nodes and calls the read-only [Hermes Labs Evidence Review checklist](https://hermes-labs.ai/services#evidence-review-mcp) over HTTPS. It needs no API key or model.

1. [Open the flow JSON](https://raw.githubusercontent.com/hermes-labs-ai/.github/main/examples/evidence-review-node-red/flow.json) and save or copy it. In the Node-RED editor, choose **Import**, load the JSON into a new flow, review the nodes, then choose **Deploy**.
2. Open the Debug sidebar and click the button on **Missing details**. Expect `details_needed` and actions for the incident lead and record owner.
3. Click **Restricted evidence**. Expect `details_needed` with one action to prepare a redacted example you have permission to share.
4. Click **Shareable reproduction**. Expect `checklist_ready` and a reminder to check permission before sharing.

To enter your own answers, edit an Inject node and choose **Deploy** again. Set `system_identified`, `expected_behavior_described` and `observed_behavior_described` to `true` or `false`. Set `evidence` to `none`, `restricted`, `shareable_reproduction` or `shareable_failing_record`. Keep logs, credentials, ticket details and identifiers out of the flow. Your four answers are the only input data in the request.

The flow assigns default roles in **Assign checklist owners**. Adapt them to your team. The checklist reflects the answers you provide and cannot establish permission to share records. It creates no ticket and runs only when triggered. If the flow rejects the four answers or the service is unavailable, the Debug sidebar shows `check_failed` with no readiness decision.

Built by Hermes Labs with AI assistance. Tested on Node-RED 5.0.10 and Node.js 24.21.0.
