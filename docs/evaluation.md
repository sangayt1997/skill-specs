# Evaluation

Skills are evaluated in three tiers, from cheap and deterministic to expensive and model-dependent. The design follows patterns observed in [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/blob/main/evals/README.md) (tiered evals, lexical routing in CI) and Anthropic's [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) (with/without-skill comparison); see [research](research.md). The implementation here is original.

| Tier | What it checks | Tool | Runs in CI | Deterministic |
| --- | --- | --- | --- | --- |
| 1. Structure | Spec compliance, layout, links, catalog/marketplace sync, eval files present | `bash scripts/validate-skills.sh` | Yes | Yes |
| 2. Routing | Whether descriptions contain the words real prompts use; description collisions | `python3 scripts/eval_routing.py` | Yes (thresholded) | Yes |
| 3. Behavior | Whether loading a skill changes what an agent does, compared to no skill | `python3 scripts/eval_behavior.py` | No (costs tokens) | No |

## Eval files

Each skill has `tests/evals/<skill-name>.json`:

```json
{
  "skill": "debugging",
  "should_trigger": ["the test suite passes locally but fails in CI with a timeout", "..."],
  "should_not_trigger": [
    {"prompt": "checkout latency doubled after the deploy, page is firing", "better_skill": "incident-response"}
  ],
  "scenarios": [
    {
      "prompt": "Users report duplicate charges after a retry. Fix it.",
      "expectations": [
        "attempts to reproduce or asks for reproduction evidence before changing code",
        "adds or proposes a regression test that fails before the fix"
      ]
    }
  ]
}
```

- `should_trigger` — realistic prompts, varied phrasing; at least three.
- `should_not_trigger` — near-misses that belong to a neighboring skill (`better_skill`) or to no skill (`null`); at least three. These define responsibility boundaries.
- `scenarios` — tasks with checkable `expectations` drawn from specific instructions in the skill, so a pass shows the skill changed behavior rather than that the model already knew.

## Tier 1 — structure

```bash
bash scripts/validate-skills.sh
```

Checks spec rules (name/description limits, name matches directory, portable frontmatter only), the 500-line limit, allowed subdirectories, that every bundled resource is referenced from `SKILL.md`, relative links, README and catalog listings, `marketplace.json` freshness, eval file schema, and trailing whitespace.

## Tier 2 — routing proxy

```bash
python3 scripts/eval_routing.py --verbose
```

Ranks all skills for each eval prompt by TF-IDF cosine similarity over `name` + `description`, the only text an agent sees before loading a skill. Reports top-1 and top-3 hit rates, the share of near-miss prompts that rank the skill first, and description pairs similar enough to confuse.

**Limits.** This is a lexical proxy. Models route on meaning, so a description can fail here and still work, and vice versa. Use it to catch descriptions that omit the vocabulary users type and to find collisions, not as proof of activation. CI enforces a floor (see `.github/workflows/validate.yml`) so regressions are visible; the floor is set below the current baseline rather than at an aspirational number.

## Tier 3 — behavior with and without the skill

```bash
python3 scripts/eval_behavior.py --skill debugging --agent-cmd "claude -p" --grader-cmd "claude -p"
python3 scripts/eval_behavior.py --skill sql --agent-cmd "codex exec -" --grader-cmd "codex exec -" --repeat 3
```

For each scenario the runner asks the agent twice — once with only the prompt, once with the `SKILL.md` body supplied as instructions — and has a grader command judge each answer against the expectations. It writes transcripts, `report.json`, and `summary.md` under `tests/results/<timestamp>/` (ignored by git; copy summaries you want to keep into this document).

**Limits.**

- Each run starts in a fresh scratch directory. A scenario may name a `fixture` directory (for example `tests/fixtures/flaky-order-test`) that is copied in first. Without a fixture, the run measures only the approach the agent proposes. Whether the agent can execute commands depends on the CLI's non-interactive permissions.
- The skill body is injected directly, so this tests instruction quality, not activation; tier 2 and manual checks cover activation.
- LLM grading is noisy and can be biased toward longer answers. Use `--repeat`, read transcripts, and treat small differences as noise.
- Prompts go to whatever service the commands call; keep scenarios free of confidential material.

## Manual activation check (per agent)

To confirm real activation on a specific agent, install the skill (see [installation](installation.md)), start a fresh session in a scratch repository, send each `should_trigger` and `should_not_trigger` prompt, and record whether the agent loaded the skill (Claude Code shows the skill being used; other agents vary). Record the agent, version, date, and results below. Do not claim support for an agent that has not been checked this way.

## Recorded results

Results are recorded only from runs that actually happened, with date and configuration.

### 2026-12-07 — tier 1 and tier 2

Command: `bash scripts/validate-skills.sh` → `Validation passed for 53 skills.` `claude plugin validate .` → `Validation passed`.

`python3 scripts/eval_routing.py` (53 skills, 318 should-trigger and 263 near-miss prompts):

| Metric | Value |
| --- | --- |
| Top-1 hit rate | 55.3% |
| Top-3 hit rate | 75.2% |
| Near-miss prompts ranking the skill first | 5.3% |

Effect of the 2.0 description rewrite on the 38 pre-existing skills: same prompts, same 53 competing skills, and only those 38 descriptions changed. The 38 are the 37 kept skills plus `query-performance`, the merge target of `indexing`.

| Descriptions | Top-1 | Top-3 | Near-miss ranked first |
| --- | --- | --- | --- |
| 1.x | 32.9% | 47.8% | 3.7% |
| 2.0 | 50.4% | 69.7% | 6.8% |

The trade-off: richer trigger vocabulary raised the near-miss rate slightly. Skills whose own prompts rank in the top 3 less than 60% of the time were: accessibility, algorithmic-efficiency, api-security, code-review, distributed-systems, documentation, incident-response, integration-testing, observability, query-performance, react, and system-design. Most of their misses are semantic prompts with little lexical overlap, for example "my list items lose their input values when I reorder them" for `react`. These are candidates for a live trigger eval, not for keyword stuffing.

CI floor: top-3 ≥ 70% and near-miss ranked first ≤ 10%.

### 2026-12-07 — tier 3 sample

Configuration: `--agent-cmd "claude -p" --grader-cmd "claude -p"` (Claude Code CLI on the default model), one run per condition, scenario 0 of each skill.

| Skill | Fixture | Baseline | With skill |
| --- | --- | --- | --- |
| query-performance | none | 3/6 | 5/6 |
| debugging | none (first run) | 1/5 | 1/5 |
| debugging | `tests/fixtures/flaky-order-test` | 2/5 | 4/5 |

What the results show:

- **query-performance.** With the skill, the answer added write, storage, and maintenance cost, checked for duplicate or regressing indexes, and gave up and down migrations. Both conditions skipped asking for the engine version and plan before choosing an index.
- **debugging, no fixture.** Both conditions correctly declined to guess, because the directory was empty. This run measured the harness, not the skill, and led to the fixture support in `eval_behavior.py`.
- **debugging, with fixture.** Both found the shared `_seen_skus` state. Only the with-skill answer gave reproduction commands and stated plainly that verification was not run. Neither listed competing hypotheses. In both conditions the non-interactive `claude -p` session did not execute the tests.

With n=1 per cell, these numbers are indicative, not statistically meaningful. Repeat with `--repeat 5` before relying on them.

Not yet evaluated: tier 3 with repeats; live activation (trigger) evals on any agent; manual activation on Codex, Gemini CLI, Cursor, and GitHub Copilot; tier 3 for skills not listed above.
