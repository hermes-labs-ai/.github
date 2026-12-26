# Six Hermes Labs skills in a new Codex project

**Can Codex find all six?** Verify ten files, [see removal stop on an edited lockfile](#remove) and [try the 85% release check](#first-use) with Evidence Review.

## Install

Use Python 3.10+, Node.js 22.20+ with npm, Git and network access. Start in `examples/six-skills` with a new project name.

<details>
<summary>Get a local copy with Git</summary>

```sh
git clone --depth 1 https://github.com/hermes-labs-ai/.github.git hermes-guide
cd hermes-guide/examples/six-skills
```

</details>

**Run one command.** Optional discovery needs macOS, `sandbox-exec` and Codex CLI (tested with 0.179.0).

**All six skills**

```sh
python3 -I install-exchange.py my-skills
```

<details>
<summary>Or install and check all six on macOS</summary>

```sh
python3 -I install-exchange.py \
  my-skills --check-codex
```

</details>

**Evidence Review alone**

```sh
python3 -I install-exchange.py coverage-demo --only hermes-evidence-review
```

<details>
<summary>Or install and check one skill on macOS</summary>

```sh
python3 -I install-exchange.py \
  coverage-demo --check-codex \
  --only hermes-evidence-review
```

</details>

- `Verified 10 files across 6 skills` means the lockfile matched and all ten file hashes agreed with the [December 25, 2026 catalog](https://github.com/agentskillexchange/skills/tree/55d94309fbbef529dfce49b25458146278470f42/skills). Evidence Review alone verifies one file.
- `Offline Codex discovery confirmed for 6 skills` means the optional check found all six names and paths in a temporary project with networking disabled. For Evidence Review alone, expect one discovery. No skill ran and no model was called.

The [installer](install-exchange.py) fetches Skills 1.5.7 from npm and the current Agent Skill Exchange repository from GitHub in a temporary home. Keep [exchange.json](exchange.json) beside the script. It maps catalog slugs to manifest names and supplies the expected SHA-256 hashes. A changed file, unexpected lockfile or existing destination stops installation. Review `.agents/skills/` and `skills-lock.json` in the new project before use.

## First use

Open `my-skills` or `coverage-demo` in Codex, type `$` and select **Hermes Labs Evidence Review**. You can also work through the calculation by reading `.agents/skills/hermes-labs-evidence-review/SKILL.md` in that project.

> We planned 100 equally weighted pass/fail cases, scored 80 and passed 72. Without MCP, calculate coverage and the possible pass rate across all 100 cases. How many more passes would we need to reach 85%?

Coverage is **80%**. The 20 missing outcomes allow a full-set pass rate of **72–92%**. At least **13 of the 20** must pass to reach 85%. The release decision stays open.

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

**Will removal keep my edits?** Run the offline tests from `examples/six-skills` with just Python 3.10+. One test edits a disposable project's lockfile, requests removal and checks that the edited file and skill remain.

```sh
python3 -I test_installer.py -v
```

Look for `test_refuses_edited_lockfile` and `ok`. In an actual project the same edit stops removal with `Stopped: Unexpected or modified skills-lock.json`.

Close any session using the project and run only the command for your installation.

**All six skills**

```sh
python3 -I install-exchange.py my-skills --remove
```

**Evidence Review alone**

```sh
python3 -I install-exchange.py coverage-demo --only hermes-evidence-review --remove
```

Removal checks the complete lockfile and every installed file first. It stops on edits, extra skill files or links. It removes the verified files and empty skill directories, leaving the project and unrelated files in place. If verification stops, inspect the changes before removing anything manually.
