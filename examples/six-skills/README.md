# Six Hermes Labs skills in a new Codex project

Install the six Agent Skill Exchange entries together, verify the ten files and try each workflow on public or synthetic inputs. The installer uses the manifest names in [exchange.json](exchange.json) so that the catalog's URL slugs work as local selectors.

## Install

Keep [install-exchange.py](install-exchange.py) and [exchange.json](exchange.json) together. Use Python 3.10 or newer, Node.js 22.20 or newer with npm, and Git. Run from this folder with a new destination name.

```sh
python3 -I install-exchange.py my-skills --check-codex
```

The optional discovery check uses macOS `sandbox-exec` and Codex CLI 0.179.0. Omit `--check-codex` for installation alone. The installer fetches Skills 1.5.7 from npm and the current Exchange repository from GitHub in a temporary home. It checks the lockfile and compares all ten SHA-256 digests with the [December 25, 2026 catalog](https://github.com/agentskillexchange/skills/tree/55d94309fbbef529dfce49b25458146278470f42/skills). A changed file, unexpected lockfile or existing destination stops installation. Review the files before using them.

Expect `Verified 10 files across 6 skills`. With the optional check, expect `Offline Codex discovery confirmed for 6 skills`. This checks the names and project paths in Codex with networking disabled. It makes no model call. The installed instructions are under `my-skills/.agents/skills/` alongside the project lockfile `my-skills/skills-lock.json`.

For just Evidence Review, use a separate directory.

```sh
python3 -I install-exchange.py coverage-demo --only hermes-evidence-review --check-codex
```

## First use

For a local calculation, read the Evidence Review instructions in `my-skills/.agents/skills/hermes-labs-evidence-review/SKILL.md`. Suppose you planned 100 equally weighted pass/fail cases, scored 80 and passed 72. Coverage is 80%. The 20 missing outcomes allow a full-set pass rate of 72–92%. At least 13 of those 20 must pass to reach 85%. To try it interactively, open Codex in the project, type `$`, select **Hermes Labs Evidence Review** and ask for the same calculation without MCP.

For the other five examples, install [uv](https://docs.astral.sh/uv/) and curl. Run the following from this folder. The command obtains the Python JSON Schema validator from PyPI. [examples.py](examples.py) uses a temporary directory, checks the hashes of public fixtures, the JUnit exporter and the receipt schema from GitHub, and runs the pinned tools via `uvx`. The search sends the public query “evaluation of language models” to arXiv with a two-result limit and a 12-second deadline.

```sh
uv run --no-project --with 'jsonschema[format]==4.25.1' python3 -I examples.py
```

| Example | Expected result |
| --- | --- |
| LintLang 0.9.0 | The gated bad configuration reports FAIL and exits 1. The clean configuration reports PASS and exits 0. |
| Little Canary 0.5.1 | The recorded replay reports PASS, BLOCK and REPLAY VERIFIED. |
| Hermes Blind 0.4.0 | The bundled synthetic session yields the goal from turn 1. |
| Hermes Rubric | The [JUnit example](https://github.com/hermes-labs-ai/hermes-rubric/tree/eefee5413d2c6749763c5f70ba7848e5ee30db70/examples/junit) exports one pass, one failure, two skipped cases and two errors. The deliberately missing and malformed inputs produce exit 2. |
| SuperSearch 0.13.0 | A completed arXiv receipt validates against the [pinned schema](https://github.com/hermes-labs-ai/supersearch/blob/a6c65932deea1df4345a98c9c87a22d76de312d9/docs/search-receipt-v1.schema.json). Results can change. |

The examples exercise the tools directly. The recorded Canary replay and frozen Rubric fixtures test their handling of saved data. The script exits 0 when all five checks match, including the expected nonzero exits.

## Remove

Close any session using the project. Run the command for the installation you created.

```sh
python3 -I install-exchange.py my-skills --remove
python3 -I install-exchange.py coverage-demo --only hermes-evidence-review --remove
```

Removal checks the complete lockfile and every installed file first. It stops on edits, extra skill files or links. It removes the verified files and empty skill directories, leaving the project and unrelated files in place. If verification stops, inspect the changes before removing anything manually.

Run the offline installer tests with `python3 -I test_installer.py`.
