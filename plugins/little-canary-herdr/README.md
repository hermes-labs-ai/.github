# Little Canary for Herdr

Open a Herdr popup to inspect the two screening decisions from Little Canary's
bundled replay. The popup shows the recorded outcomes and the replay verification
status. The replay makes no network or model calls and does not evaluate your agent.

## Install

Requires Herdr 0.9.5 or later on macOS or Linux, Git, and Python 3.9 or later. Install
[Little Canary 0.5.2](https://pypi.org/project/little-canary/0.5.2/) separately
and make sure `python3` and `little-canary` are on the Herdr server's `PATH`.

Install the plugin from the repository's default branch once it is available there.

```sh
herdr plugin install hermes-labs-ai/.github/plugins/little-canary-herdr
```

To pin a reviewed revision, add `--ref` followed by its full commit ID.

## Open the replay

Open the replay from your Herdr session.

```sh
herdr plugin pane open --plugin hermes-labs.little-canary --entrypoint replay
```

Press Enter to close the popup. It requires an explicit open and runs
`little-canary demo --replay --json` using the installed CLI.
