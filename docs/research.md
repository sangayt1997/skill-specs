# Research and Benchmarking

**Research date:** 2026-12-07. Metrics were retrieved from the GitHub REST API (`gh api repos/<owner>/<repo>`) on that date; a sample (superpowers, anthropics/skills, trailofbits/skills, addyosmani/agent-skills) was re-queried to confirm. Platform facts were read from official documentation (URLs in [compatibility](compatibility.md#sources-read-2026-12-07)). Popularity was recorded but not treated as evidence of quality; patterns were adopted only where they are technically sound for this repository.

Per-skill domain sources (standards, RFCs, official docs) remain in [research references](research-references.md).

## Specification and platforms

- **Agent Skills specification** (<https://agentskills.io/specification>): `name` 1–64 chars, lowercase/digits/hyphens, matching the directory; `description` 1–1024 chars; optional `license`, `compatibility` (≤500), `metadata`, experimental `allowed-tools`; optional `scripts/`, `references/`, `assets/`; keep `SKILL.md` under 500 lines and ~5,000 tokens; metadata (~100 tokens) loads at startup, body on activation, resources on demand. Reference validator `skills-ref` (<https://github.com/agentskills/agentskills/tree/main/skills-ref>) is described by its README as "for demonstration purposes only".
- **Native support verified** in Claude Code, OpenAI Codex, Gemini CLI, Cursor, and GitHub Copilot. `.agents/skills/` is the most widely shared discovery path; Claude Code uses `.claude/skills/` and plugins. Details in [compatibility](compatibility.md).
- **`skills` CLI** (<https://github.com/vercel-labs/skills>) discovers nested `skills/<category>/<name>/` up to three levels and reads `.claude-plugin/marketplace.json`; it overwrites same-named skills from different sources.
- **AGENTS.md** (<https://agents.md/>) is supported by Codex, Gemini CLI, Cursor, Copilot, and many others; Claude Code is not on its supporter list.

## Benchmark repositories

| Repository | Stars | Forks | License | Last push | Skills (approx.) | Layout |
| --- | --- | --- | --- | --- | --- | --- |
| [obra/superpowers](https://github.com/obra/superpowers) | 334,325 | 29,938 | MIT | 2026-11-28 | 15 | flat |
| [mattpocock/skills](https://github.com/mattpocock/skills) | 341,827 | 29,020 | MIT | 2026-12-07 | 40 | categorized |
| [anthropics/skills](https://github.com/anthropics/skills) | 205,442 | 24,078 | none at root (per-skill LICENSE.txt) | 2026-12-04 | ~19 | flat, scripts/assets |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 123,426 | 7,533 | Apache-2.0 | 2026-12-07 | 1 router + ~20 sub-commands | `reference/*.md` |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | 123,243 | 12,816 | MIT | 2026-12-03 | 26 | flat + `evals/` |
| [wshobson/agents](https://github.com/wshobson/agents) | 43,318 | 4,587 | MIT | 2026-12-07 | 185 | `plugins/<domain>/skills/` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | 41,905 | 5,520 | MIT | 2026-12-07 | ~473 | flat + plugins |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | 35,610 | 3,119 | none | 2026-11-20 | 9 | flat, `rules/` |
| [openai/skills](https://github.com/openai/skills) | 29,366 | 2,097 | none | 2026-10-28 | 44 | tiered; README points to openai/plugins (deprecated) |
| [trailofbits/skills](https://github.com/trailofbits/skills) | 8,700 | 762 | CC-BY-SA-4.0 | 2026-12-02 | ~99 | `plugins/<plugin>/skills/` |
| [google-gemini/gemini-skills](https://github.com/google-gemini/gemini-skills) | 5,138 | 568 | Apache-2.0 | 2026-12-07 | 5 | flat |
| [microsoft/skills](https://github.com/microsoft/skills) | 3,320 | 387 | MIT | 2026-12-07 | ~215 | per-language plugins |

## Findings

**Descriptions drive activation.** Effective repositories write descriptions as capability + "Use when …" triggers + explicit hand-offs to sibling skills (trailofbits, addyosmani). Anthropic's skill-creator notes models tend to under-trigger, so descriptions should be specific and slightly assertive. → Adopted: every description now ends with `Not for … (use x)` boundaries; routing eval checks vocabulary.

**Progressive disclosure.** impeccable keeps an 89-line router and loads `reference/*.md` per sub-command; anthropics keeps bodies under 500 lines. → Adopted: the single-file rule was relaxed to allow `references/`/`assets/` when a skill has mode-specific detail; the validator requires every resource to be linked from `SKILL.md`.

**Evidence before completion.** superpowers' `verification-before-completion` and "rationalizations to reject" sections (also trailofbits) counter agents declaring success early. → Adopted in spirit: every skill's Report section separates checks run from checks recommended; new workflow skills (`debugging`, `refactoring`, `git-workflow`) list anti-patterns explicitly. Not adopted: a mandatory end-to-end workflow, which superpowers imposes and which conflicts with this repo's "adapt to the project" principle.

**Evaluation.** Only a few repositories test skills: anthropics (with/without-skill subagent runs, trigger evals via `claude -p`), addyosmani (structural → TF-IDF routing in CI with collision detection → headless behavioral runs), trailofbits (`case.yaml` + graders), microsoft (Copilot SDK harness), wshobson (static scoring snapshot; LLM judge marked experimental). google-gemini reports eval numbers in its README without published harness code. → Adopted: three-tier evaluation ([evaluation](evaluation.md)), agent-neutral runners.

**Distribution.** Single source distributed via `.claude-plugin/marketplace.json` plus `npx skills` compatibility (wshobson, addyosmani, gemini). Anti-pattern: copying skills into ~20 per-agent folders (impeccable). → Adopted: generated per-category marketplace, `npx skills`, and a no-overwrite installer.

**Scale vs. quality.** Very large catalogs (awesome-copilot ~473, wshobson 185) show overlapping descriptions, making activation ambiguous. → This repo grew from 39 to 53 skills only where the SDLC audit found a gap, and merged one overlapping pair.

## Security observations

- Installers that execute remote packages (`npx skills`, `npx impeccable install`) should be version-pinned in automation.
- Repositories bundling hundreds of executable scripts (anthropics, microsoft) require review before agents run them. This repo ships no executable scripts inside skills.
- Large community catalogs are the largest prompt-injection surface; review third-party skills before installing (see `agent-skill-authoring`).
- Search results surfaced offensive-tooling skill packs (e.g. EDR evasion); these were excluded from the benchmark.

## Licensing

No external text was copied. Repositories were used as references for structure and practices only. CC-BY-SA content (trailofbits) and repositories without a root license (anthropics/skills, vercel-labs/agent-skills, openai/skills) were not adapted. See [attributions](attributions.md).
