<div align="center">

<h1>Hermes Labs</h1>

Hermes Labs builds reliability infrastructure for AI agents and publishes open-source tools and research. We’re a [GitHub Technology Partner](https://hermes-labs.ai/about#infrastructure).

Maintainers merged our fixes for lost system prompts in [Microsoft Semantic Kernel](https://github.com/microsoft/semantic-kernel/pull/13610), Claude tool binding in [LangChain](https://github.com/langchain-ai/langchain/pull/35544) and empty evaluation sets in [DSPy](https://github.com/stanfordnlp/dspy/pull/9978).

**[Compare two synthetic runs](https://hermes-labs.ai/research/playground)**

Choose **Flip two**. Both runs score 50% on four questions. Which answer got worse?

</div>

[Check an agent’s instructions](https://hermes-labs.ai/lintlang) with LintLang. [Edit a tool description and rescan it](https://lintlang.ai/playground) or [replay Little Canary’s input checks](https://hermes-labs.ai/little-canary#little-canary-offline-replay). **[Explore our engineering](https://hermes-labs.ai/engineering)** · **[Browse the open-source catalog](https://hermes-labs.ai/open-source)** · **[Get help with a production failure](https://hermes-labs.ai/services)**

Agent systems can pass conventional evaluations and still fail silently in production. Instructions get dropped. Tools report success they did not achieve. Retrieved context changes meaning. Memory drifts. Policies weaken across long workflows. Evidence no longer explains why an action happened.

Hermes Labs provides engineering services to diagnose these failures and harden the operational layers where they occur: prompts, tool interfaces, retrieval, memory, policies, runtime controls, and evidence.

[Run the OpenTelemetry evidence check](https://github.com/hermes-labs-ai/hermes-rubric/tree/bb130a817304ada582088273c96e926a5080468c/examples/opentelemetry) to see a synthetic assessment stop when required spans are missing or failed. [Inspect CISA’s scoring-record correction](https://hermes-labs.ai/case-studies/cisa-vulnrichment-score-consistency) for the original record, the corrected record, and a reproducible check.

---

## What we do

[![Site](https://img.shields.io/badge/hermes--labs.ai-visit-4F46E5)](https://hermes-labs.ai)
[![Research](https://img.shields.io/badge/research-six%20papers-1682D4)](https://hermes-labs.ai/research)
[![Open source](https://img.shields.io/badge/open%20source-catalog-0F766E)](https://hermes-labs.ai/open-source)
[![Writing](https://img.shields.io/badge/writing-Substack-FF6719?logo=substack&logoColor=white)](https://hermeslabs.substack.com)

**A scan passes, but the agent calls the wrong tool.** In our example, a customer asks for an itemized bill and the agent looks up their name. The tool catalog passes LintLang’s static checks. [Check the recorded calls against the two tasks](https://lintlang.ai/docs/concepts#check-tool-choice-after-a-clean-scan) with a free offline script.

**Seeing this in your workflow?** [Ask about a paid diagnosis](https://hermes-labs.ai/?lead_origin=lintlang-diagnosis#written-brief). Describe what you expected, what happened and what it blocked. Keep prompts, logs and customer data private.

- **Diagnosis.** We investigate one failure across instructions, tools, retrieval or memory. You get a written account of what we could reproduce, what the evidence supports and which fix or further check we recommend.
- **Engineering.** If you want us to implement the fix, we agree on the change and a regression test that would catch the failure again.

[Send a brief for another workflow](https://hermes-labs.ai/#written-brief). On either form, select the quote option to request a price and estimated delivery date.

**Can you clear an 85% release threshold?** Of 100 planned tests, 72 passed and 20 remain unscored. [Try the Dify example](https://github.com/hermes-labs-ai/.github/tree/main/examples/dify-pass-target) to see why a 90% pass rate on scored tests leaves the decision open.

From an MCP client, [connect to Evidence Review](https://hermes-labs.ai/services#evidence-review-mcp) to try a runnable example and check what to include in a brief. [MCP Registry listing](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.hermes-labs-ai%2Fevidence-review/versions/latest)

> **Example prompt**<br>Use Evidence Review’s `assess_evidence_coverage` tool. Of 100 equally weighted pass/fail cases, 80 were scored and 72 passed. We have an independent case list and inspected the failures. What range is possible across all 100? How many of the missing cases must pass to reach 85%? If the tool is unavailable, say so.

[Verify the 72–92% range with curl](https://github.com/hermes-labs-ai/.github/tree/main/examples/evidence-review-claude-managed-agents#check-the-arithmetic-without-a-model) without a model or API key. If the pass count is unknown, omit `observed_passes`. A zero means none of the 80 scored cases passed.

---

## The operational layer

**In agent systems, language is part of the runtime.**

System prompts, tool descriptions, retrieved context, memory, summaries, policies, and evaluation criteria do not merely describe a system. They condition what it notices, chooses, remembers, and does.

We treat this operational layer as an engineering surface: something that can be inspected before deployment, tested under adversarial conditions, controlled at runtime, and verified after an action occurs.

That is where systems can remain technically healthy while silently doing the wrong thing.

---

## Open-source reliability tools

Try two examples in your browser.

- **LintLang** · Compare [DeerFlow’s original skill](https://lintlang.ai/playground?mode=skill#deerflow-before) with [the merged fix](https://lintlang.ai/playground?mode=skill#deerflow-after). On each page, choose **Load file**, then **Run scan**. The original skill’s name differs from its folder name (`H1.9`, `REVIEW`). The fix passes.
- **Strict Schema Check** · [Repair a duplicate `null` in a JSON Schema example](https://hermes-labs.ai/research/examples/strict-schema-check/index.html#nullable).

Choose an installation route: [agent plugins](https://github.com/hermes-labs-ai/plugins) for Claude Code, Codex, or GitHub Copilot; [the shared Homebrew tap](https://github.com/hermes-labs-ai/homebrew-tap) for packaged command-line tools. Each catalog lists its available tools; product repositories retain their source, releases, and issue trackers.

- [LintLang](https://github.com/hermes-labs-ai/lintlang) — statically check agent instructions, configuration, and tool descriptions before they ship. [Scan two similar tools](https://huggingface.co/spaces/hermes-labs-ai/lintlang-playground), then load the example fix and scan again.
- [zer0dex](https://github.com/hermes-labs-ai/zer0dex) — explore a readable local memory index alongside vector retrieval.
- [Little Canary](https://github.com/hermes-labs-ai/little-canary) — probe untrusted input for prompt-injection risk before it reaches the primary workflow. [Change the review schedule in marimo](https://molab.marimo.io/github/hermes-labs-ai/research-playground/blob/main/examples/review-queue/review_queue.py/wasm) to see how a Friday spike can leave flagged tickets waiting. The simulation uses fictional tickets.
- [Fidelis](https://github.com/hermes-labs-ai/fidelis) — retrieve original local passages verbatim in the default memory path. [Try a saved retrieval question in your browser](https://hermes-labs.ai/fidelis#trace).
- [Hermes Blind](https://github.com/hermes-labs-ai/hermes-blind) — recover the first request from a local Claude Code or Codex session. [Try the bundled demo](https://github.com/hermes-labs-ai/hermes-blind/blob/e8301bccdfed3de535c23a12bf93244f72a063b2/README.md#quickstart).
- [LangState](https://github.com/hermes-labs-ai/langstate) — [check which phrases survived a handoff](https://github.com/hermes-labs-ai/langstate/blob/ed460aca65ac8f1ac87fe348596a973cd73ba23e/README.md#check-the-missing-phrase). A summary can keep the words and reverse the instruction.

<details>
<summary>Try both tools · What did the installer handoff lose?</summary>

Use [uv](https://docs.astral.sh/uv/) in Bash or Zsh. After the packages download, both examples process synthetic data locally. You need no model, credentials or personal logs.

**1. Recover the request.** Run the demo and compare the original anchor with the [sample session](https://github.com/hermes-labs-ai/hermes-blind/blob/e8301bccdfed3de535c23a12bf93244f72a063b2/src/hermes_blind/synthetic-demo.jsonl).

```sh
uvx hermes-blind==0.5.0 demo
```

The last request asks about build logs. The first asks you to ship the installer, verify a clean install **and** check that existing configuration files stay intact. Confirm the source and any later corrections before reusing a recovered request.

**2. Compare three handoffs.** Run the block as written. It already contains both sentences from the first request. If uv warns that `--no-project` was provided but no project was found, you can ignore that warning for this standalone example.

```sh
uv run --no-project \
  --with langstate==0.2.5 \
  python - <<'PY'
from langstate import validate

goal = (
    "Ship the sample "
    "installer and verify it "
    "from a clean environment."
)
check = (
    "Verify that it leaves "
    "the existing "
    "configuration files "
    "intact."
)
source = goal + " " + check
skip = " Do not " + (
    check.lower()
)

def turn(role, text):
    return [dict(
        role=role, content=text
    )]

before = turn("user", source)
for label, text in [
    ("A", goal),
    ("B", goal + skip),
    ("C", source),
]:
    test = validate(
        before,
        turn("system", text),
        facts=[goal, check]
    )
    print(label, text)
    print("Lost", test.dropped)
PY
```

**A** drops the configuration check. **B** and **C** both show an empty list, `[]`. Now read each version and ask whether the next person must verify that existing files stay intact. B tells them to skip that check. Only C preserves the instruction. You make that judgment separately from the phrase match.

</details>

- [Hermeneutic](https://github.com/hermes-labs-ai/hermeneutic) — turn past agent corrections into guidance for similar tasks. [Try the correction-memory preview](https://github.com/hermes-labs-ai/hermeneutic#try-correction-memory).
- [Hermes Rubric](https://github.com/hermes-labs-ai/hermes-rubric) — score agent outputs against cited evidence or [rescore an Inspect AI log](https://github.com/hermes-labs-ai/hermes-rubric/blob/main/docs/ADAPTERS.md#inspect-ai-scorer). [Create a Markdown report offline](https://github.com/hermes-labs-ai/hermes-rubric/blob/main/docs/quickstart.md#create-a-markdown-report-offline).
- [Eval Coverage Check](https://github.com/hermes-labs-ai/eval-coverage-check) — check which planned cases received scores and which went missing. [Compare two Inspect AI runs in your browser](https://hermes-labs.ai/research/examples/eval-coverage-check/index.html#compare).
- [SuperSearch](https://github.com/hermes-labs-ai/supersearch) — search public sources under one deadline and see which searches completed or failed. [Inspect a search receipt](https://github.com/hermes-labs-ai/supersearch#inspect-a-search-receipt).

Use the [open-source catalog](https://hermes-labs.ai/open-source) and each repository README for current maturity, installation, limitations, and supporting evidence before adoption.

---

## Research behind the engineering

How much can one vignette change a result? [Replay the Gemini follow-up](https://huggingface.co/spaces/hermes-labs-ai/gemini-null-result-replay) and omit Compound QX-7. Compare the new mean with the original estimate. Use the Asymmetric Burden notebook in [Research Playground](https://github.com/hermes-labs-ai/research-playground) to count complete pairs.

- **[Tool Differentia: Relational Static Analysis for AI Agent Tool Descriptions](https://doi.org/10.5281/zenodo.21817243).** A bounded deterministic analysis of the distinguishing information neighboring AI-agent tool descriptions do or do not provide; it documents LintLang H1.6 and does not establish semantic distinguishability or runtime-selection correctness.
- **[Behavioral Canarying for Prompt Injection: Powerless Model Probes with Explicit Coverage Semantics](https://doi.org/10.5281/zenodo.21818564).** A technical note on pre-execution prompt-injection sensing that separates routing disposition from evidence that inspection ran; it does not claim universal detection, formal security, or aggregate accuracy for the current release.
- **[The Generative Horizon](https://doi.org/10.5281/zenodo.21659634).** A conceptual paper on model self-report, recursive interpretive conditioning, and the boundary between measured representations and claims about inner states.
- **[Precise Records, Unstable Meanings](https://doi.org/10.5281/zenodo.21652317).** A measurement-validity audit of claims derived from AI agent telemetry.
- **[A Taxonomy of Epistemic Failure Modes in Large Language Models](https://doi.org/10.5281/zenodo.19042469).** A taxonomy of seven structural epistemic failure modes.
- **[The Asymmetric Burden of Proof](https://doi.org/10.5281/zenodo.18867694).** A matched-vignette study of null-result asymmetry.

Read the [research index](https://hermes-labs.ai/research) for abstracts, hosted copies, and citation exports.

Machine-readable publication record: [JSON](https://raw.githubusercontent.com/hermes-labs-ai/hermes-publications/main/publications.json) · [JSON-LD](https://raw.githubusercontent.com/hermes-labs-ai/hermes-publications/main/publications.jsonld) · [BibTeX](https://raw.githubusercontent.com/hermes-labs-ai/hermes-publications/main/CITATION.bib).

Machine discovery for agents: [llms.txt](https://hermes-labs.ai/llms.txt) · [full context](https://hermes-labs.ai/llms-full.txt) · [software catalog JSON](https://hermes-labs.ai/software-catalog.json) · [contribution ledger JSON](https://hermes-labs.ai/contributions.json).

---

## Contributions beyond Hermes Labs

<!-- hermes-contributions:start -->
Hermes Labs researches AI agent failures and engineers fixes.

- [Microsoft Semantic Kernel](https://github.com/microsoft/semantic-kernel/pull/13610) — Preserved the first system or developer message during chat-history truncation. [Case study](https://hermes-labs.ai/case-studies/fixing-semantic-kernel-deleted-system-prompts).
- [LangChain](https://github.com/langchain-ai/langchain/pull/35544) — Fixed Claude tool calls with extended thinking by omitting forced tool choice. [Case study](https://hermes-labs.ai/case-studies/fixing-langchain-thinking-tools-crash).

[Public evidence index](https://hermes-labs.ai/open-source/contributions#qualified).

### Other historical upstream work

Engineering and technical documentation accepted by external projects, plus reports that led to implemented upstream fixes.

- [microsoft/semantic-kernel #13635](https://github.com/microsoft/semantic-kernel/pull/13635) — Use value equality to avoid duplicate null entries in strict JSON Schema type arrays, with three regression tests. [Case study](https://hermes-labs.ai/case-studies/fixing-semantic-kernel-duplicate-null-schema).
- [stanfordnlp/dspy #9978](https://github.com/stanfordnlp/dspy/pull/9978) — Reject an empty Evaluate devset with a descriptive ValueError before metric-summary division, with a regression test. [Case study](https://hermes-labs.ai/case-studies/fixing-dspy-empty-devset).

### Selected historical integrations and adoption

Working integrations accepted upstream, and independent developers building on our tools and ideas.

- **LintLang in other workflows:** [Larch’s original CI integration](https://github.com/character-ai/larch/pull/7960), [the scan command in Larch v58](https://github.com/zhupanov/larch/blob/887a7b9876facf17401e8dc8c1b7686300425aac/.github/workflows/ci.yaml#L346-L347) and [independent Gentoo Haven packaging](https://github.com/thehaven/haven-overlay/tree/fbed4463d4e213a3bce98babbfc72ef78722d255/dev-util/lintlang).
- **Little Canary in other projects:** [Orbit's agent adapter](https://github.com/samvitgersappa/Orbit/pull/1) and [Preflight's independently adapted inspection techniques](https://github.com/DavidMChan/preflight/commit/186ce43c1ce122aba82c1904e777517834d1bc90).
- **zer0dex-inspired memory architecture:** [AllSource's independent implementation](https://github.com/all-source-os/all-source/blob/5d5cd154a165ee3bc1c1d95c47559f0be22ccf78/apps/web/content/from-zerodex-to-allsource.mdx).

[Full record and attribution](https://hermes-labs.ai/open-source/contributions) · [Structured ledger](https://hermes-labs.ai/contributions.json).
<!-- hermes-contributions:end -->

This work may be executed through human-directed autonomous engineering infrastructure. [Rolando Bosch](https://github.com/roli-lpci) is the responsible human contributor.

---

## More from our stack

We keep additional reference implementations and research concepts public so others can inspect, test, fork, and develop them.

Public does not automatically mean flagship or production-ready. Browse the [full GitHub catalog](https://github.com/orgs/hermes-labs-ai/repositories) and each repository's own status, installation instructions, and limitations.

---

Support the public work — [GitHub Sponsors](https://github.com/sponsors/hermes-labs-ai) helps fund Hermes Labs’ open-source tools, evaluations, upstream fixes, migrations, and maintenance.

*[Rolando Bosch](https://www.linkedin.com/in/rolibosch/) founded Hermes Labs in 2026. We’re based in Miami, Florida. [roli@hermes-labs.ai](mailto:roli@hermes-labs.ai) · [hermes-labs.ai](https://hermes-labs.ai)*
