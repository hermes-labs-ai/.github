# Release Evidence Review on Open VSX

Use [Evidence Review on Open VSX](https://github.com/hermes-labs-ai/.github/actions/workflows/publish-evidence-review-open-vsx.yml)
for updates to `hermes-labs-ai.evidence-review`. Only manual runs from `main`
are eligible. This workflow does not update the MCP Registry or Visual Studio Marketplace.

1. Merge the reviewed version bump in `plugins/evidence-review-vscode`.
   Check the [publisher queue](https://open-vsx.org/publish) and
   [public versions](https://open-vsx.org/api/hermes-labs-ai/evidence-review).
   Stop if the version is pending, already public, or a previous submission is uncertain.
2. Run the workflow on `main` with the version and **leave the digest blank**.
   Download the candidate artifact. Check the extracted VSIX against the summary
   with `shasum -a 256 evidence-review.vsix`. Test it in an isolated profile.
   Keep the release review, source revision and digest together.
3. Only for an authorized release, confirm the same revision and empty queue
   again. Start a new manual run with the same version and reviewed digest.
   A changed digest requires a new review. The publish job exchanges the GitHub
   identity through `ovsx publish --trusted-publishing`. Do not supply a personal token.
4. A successful submission may still be under review. Check the queue before any
   retry, including after timeouts. Wait for the [public listing](https://open-vsx.org/extension/hermes-labs-ai/evidence-review).
   Compare the public download with the reviewed SHA-256, install by gallery ID
   in a clean profile, and check the version and read-only MCP tools.

## Configuration

The [Open VSX trusted publisher](https://github.com/eclipse-openvsx/openvsx/wiki/Trusted-Publishing)
must match the repository `hermes-labs-ai/.github`, workflow filename
`publish-evidence-review-open-vsx.yml`, environment `open-vsx-evidence-review`,
and only this extension. Keep the GitHub environment limited to the branch
`main` with no tags. Recheck these bindings after any rename.
To stop publishing, disable the workflow and remove this extension's registration
through the authorized owner. Leave published versions intact.
