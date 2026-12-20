# Little Canary for Herdr

Open a Herdr popup to inspect the two screening decisions from Little Canary's
bundled replay. The popup shows the recorded outcomes and the replay verification
status. The replay makes no network or model calls and does not evaluate your agent.

## Install

Requires Herdr 0.9.5 or later on macOS or Linux, Git, and Python 3.9 or later.
Install [Little Canary 0.6.0](https://pypi.org/project/little-canary/0.6.0/)
separately. Plugin 0.1.1 also accepts an existing
[0.5.2](https://pypi.org/project/little-canary/0.5.2/) installation.
Make sure `python3` and `little-canary` are on the Herdr server's `PATH`.

Check the CLI version, then install the plugin from the default branch.

```sh
little-canary --version
herdr plugin install hermes-labs-ai/.github/plugins/little-canary-herdr
```

If you installed plugin 0.1.0 from the default branch, run
`herdr plugin update hermes-labs.little-canary` before upgrading the CLI.
The older plugin requires Little Canary 0.5.2. To pin a reviewed revision,
add `--ref` and its full commit ID to the install command. Updating a
pinned plugin keeps its requested ref.

## Open the replay

Open the replay from your Herdr session.

```sh
herdr plugin pane open --plugin hermes-labs.little-canary --entrypoint replay
```

Look for `REPLAY VERIFIED`, `clean` with `PASS`, and `c1-05` with `BLOCK`.
Press Enter to close the popup. It requires an explicit open and runs
`little-canary demo --replay --json` using the installed CLI.
