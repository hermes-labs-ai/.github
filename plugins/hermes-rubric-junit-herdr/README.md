# Hermes Rubric JUnit policy replay for Herdr

Open a Herdr popup to inspect a saved report with one pass, one skip, and zero
failures. The popup verifies and parses the bundled XML locally and displays the
hold reason. It shows two saved exit codes from the same two-case configuration.

- Hermes Rubric v1.3.2 producer exited **1** because partial coverage held the
  fallback assessment. The workflow job running the producer is the required CI
  check.
- JUnit Report Action v6.7.1 reporter exited **0** in the independently verified
  offline exercise with `require_passed_tests` and `fail_on_failure` enabled.
  Its successful check records the JUnit outcomes.
  [Reporter replay evidence](https://github.com/mikepenz/action-junit-report/pull/1689)

The popup reads the recorded XML and runs neither tool. Read the
[frozen exercise](https://github.com/hermes-labs-ai/hermes-rubric/tree/d2b5079f634992db30b43c0dc10812426c4b9871/examples/junit)
or play the [52-second Audio Notes episode with transcript](https://hermes-labs.ai/media/junit-policy-hold/transcript.html).

## Install and open

Requires Herdr 0.9.5 or later on macOS or Linux, Python 3.9 or later on the Herdr
server's `PATH` as `python3`, and Git for remote installation. Install the plugin
from the repository's default branch once it is available there.

```sh
herdr plugin install hermes-labs-ai/.github/plugins/hermes-rubric-junit-herdr
```

Add `--ref` and a full commit ID to pin a reviewed revision. To try a local
checkout, run `herdr plugin link ./plugins/hermes-rubric-junit-herdr` from the
repository root.

Open the popup from your Herdr session. Press Enter to close it.

```sh
herdr plugin pane open --plugin hermes-labs.rubric-junit --entrypoint replay
```

## Report provenance

[assessment.xml](assessment.xml) was generated offline with the Hermes Rubric
v1.3.2 exporter and the two synthetic assessment fixtures from release commit
`d2b5079f634992db30b43c0dc10812426c4b9871`. From that checkout's
`examples/junit` directory, with `HERMES_JUNIT_SCRATCH` set to an existing
writable scratch directory, run the exporter.

```sh
python3 -I export_junit.py --minimum-score=8 \
  --output="$HERMES_JUNIT_SCRATCH/assessment.xml" -- \
  candidate=fixtures/complete.json fallback=fixtures/partial.json
```

The command exits 1 and writes the report. The SHA-256 digests identify the exact
producer, inputs, and bundled output.

| File | SHA-256 |
| --- | --- |
| `export_junit.py` | `89ac8ffbcc4dde940da0daac42b2812bb89cab9a609c4fafad4c681e8c04789a` |
| `fixtures/complete.json` | `fb05ecf6b8bed7c7e3f2348357502d0a4753ed402bdb8cff513f1edb32ecd690` |
| `fixtures/partial.json` | `2271d6b130e71515b32046f87d5765209f56e898b1dfdf3721403fc1a98b362e` |
| `assessment.xml` | `77ce3a0b827f478a7b35736c12bc0af5e4d1f4544237b6089eab9d19058f9745` |

The report derives from Hermes Labs' Apache-2.0–licensed Rubric release.
The original copyright and license text are in [LICENSE-RUBRIC](LICENSE-RUBRIC).
