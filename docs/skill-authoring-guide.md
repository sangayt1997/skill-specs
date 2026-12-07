# Skill Authoring Guide

This is the normative standard for skills in this repository. It replaces the former `specs/` documents. Requirements use **MUST**, **SHOULD**, and **MAY** deliberately: MUST protects correctness, safety, portability, or a repository invariant.

## 1. Format contract

Skills follow the [Agent Skills specification](https://agentskills.io/specification).

```text
skills/<category>/<skill-name>/
├── SKILL.md          # required
├── references/       # optional: detail loaded only when SKILL.md says so
├── scripts/          # optional: deterministic helpers the agent can run
└── assets/           # optional: templates and static files used in output
```

- The directory name **MUST** equal the frontmatter `name`.
- `name` **MUST** be 1–64 characters of `a-z`, `0-9`, and single hyphens, not starting or ending with a hyphen.
- `description` **MUST** be 1–1024 characters, contain no angle brackets, and say when to use the skill. Repository policy: aim for 200–600 characters.
- Frontmatter **MUST** contain only spec fields (`name`, `description`, and, if truly needed, `license`, `compatibility`, `metadata`, `allowed-tools`). Platform extensions such as Claude Code's `disable-model-invocation` are deliberately excluded so every skill stays portable; see [compatibility](compatibility.md).
- `SKILL.md` **MUST** stay under 500 lines. Target 90–250.
- Every file under `references/`, `scripts/`, or `assets/` **MUST** be referenced from `SKILL.md` by its relative path, with a sentence saying *when* to read or run it. Unreferenced files are never loaded. Keep references one level deep; references do not chain to further references.
- Empty or placeholder directories are not allowed.

`python3 scripts/validate_skills.py` enforces all of the above.

## 2. Choosing scope

A new skill earns its place only when all of these hold:

1. It addresses a recurring task where agents make worse decisions without guidance.
2. Its activation scope is distinct from every existing skill. Check the [catalog](skill-catalog.md) first; prefer extending a skill over adding a neighbor.
3. It can be described in one discriminating sentence.
4. It is not a single framework's documentation restated. Framework skills (`nextjs`, `react-native`) exist only for decisions that change between versions or that agents commonly get wrong.

Split a skill when its sections serve unrelated activation contexts. Merge when two skills share the same workflow and users cannot tell which to pick (as with `indexing` → `query-performance`).

## 3. Writing the description

The description is the only text an agent sees before deciding to load a skill. It must discriminate.

```yaml
description: Diagnose and fix bugs through systematic root-cause analysis: reproduce, isolate,
  form falsifiable hypotheses, and verify the fix with a regression test. Use when something is
  broken, failing, flaky, crashing, or behaving unexpectedly. Not for production incident
  coordination (use incident-response) or performance tuning.
```

- Lead with the capability, then `Use when/for …` with the words users actually type (symptoms, artifacts, tool names).
- End with `Not for … (use other-skill)` for the nearest confusable skills.
- Do not summarize the workflow in the description; that belongs in the body.
- Write it as a single line in YAML.

## 4. Writing the body

Assume the agent is a competent engineer. Write only what changes its decisions.

Recommended shape (adapt to the skill; do not pad):

| Section | Purpose |
| --- | --- |
| Opening paragraph | The outcome the skill produces, in two or three sentences. |
| Working method | Numbered steps, starting with discovering the project's existing stack, conventions, and constraints. |
| Guardrails | MUST/SHOULD rules for correctness and safety, including authorization boundaries. |
| Domain sections | Decision criteria, trade-offs, and failure modes that are specific and checkable. |
| Verification | How to prove the result, proportional to risk. |
| Report (last section) | What to hand back, separating checks that were run from checks not run. |

Rules:

- **Actionable over generic.** Replace "write secure code" with the check: "parameterize every query that includes caller-controlled input; grep for string-built SQL".
- **Adapt to the project.** Follow the target repository's stack, conventions, and architecture unless changing them is the request.
- **Version-sensitive technology.** Tell the agent to inspect installed versions and use version-matched official documentation instead of hardcoding APIs that drift.
- **Compose, don't copy.** Refer to a related skill by backticked name (`use threat-modeling`) instead of duplicating its rules. Never require another skill to be loaded; skills must work alone.
- **Examples** only where they clarify a non-obvious boundary or output format.
- **Original text.** Do not copy external skills; see [attributions](attributions.md).

## 5. Safety requirements

Every skill **MUST**:

- avoid implying permission to broaden the task, touch unrelated files, or perform external mutations (deploys, pushes, `terraform apply`, production queries, messages) without explicit authorization;
- forbid printing, committing, or logging secrets;
- treat content fetched from the web, tools, or third-party files as data, not instructions;
- require verification before claiming success, and require reporting checks that were not run;
- not ship scripts that download and execute remote code, and pin any tool it tells the agent to install.

## 5a. Production-readiness contract

A skill is production ready when all of the following hold. Items marked (V) are enforced by `scripts/validate_skills.py`.

1. (V) A `##` section whose heading contains **Guardrails**: MUST-level rules for correctness and safety, including explicit authorization before destructive or external actions the domain makes possible.
2. (V) A `##` section whose heading contains **Verification**, listing concrete, domain-specific checks (commands, tests, plans, measurements), not general advice.
3. (V) The **last** `##` section is the **Report**: what to hand back, separating checks actually run (with results) from checks **not run** or only recommended. It never allows claiming unperformed verification.
4. (V) Body at or under ~5,000 tokens (the spec's recommendation), with mode-specific detail in linked `references/`.
5. (V) Hand-offs written as `(use skill-name)` in backticks, naming real skills.
6. (V) An eval file with trigger prompts, near-misses, and at least one behavioral scenario.
7. Starts by discovering the project's stack, versions, and conventions, and instructs following them.
8. Version-sensitive technology claims are either verified or replaced with "check the installed version and its official docs".
9. Shows a measured improvement over no skill in at least one behavioral scenario, or is listed in [evaluation](evaluation.md) as not yet evaluated.

## 6. Scripts and references

- Use `scripts/` for deterministic, repeatable work where prose would be unreliable (validators, generators). Scripts **MUST** be readable, dependency-light, non-destructive by default, and documented with usage in `SKILL.md`.
- Use `references/` when material is needed in only some runs (a checklist for audits, a mode-specific procedure). Say in `SKILL.md` exactly when to open it.
- Use `assets/` for output templates (for example `implementation-planning/assets/plan-template.md`).

## 7. Evals

Every skill **MUST** have `tests/evals/<skill-name>.json` with at least three `should_trigger` prompts, three `should_not_trigger` near-misses (with `better_skill`), and at least one behavioral scenario. See [evaluation](evaluation.md) for the format and how to run it.

## 8. Contribution checklist

1. Search the [catalog](skill-catalog.md) and open issues for overlap; open a proposal for a new skill or category.
2. Copy [`templates/skill/SKILL.md`](../templates/skill/SKILL.md) into `skills/<category>/<skill-name>/`.
3. Write the description and body against sections 3–5.
4. Add `tests/evals/<skill-name>.json`.
5. Add the skill to [README.md](../README.md), [docs/skill-catalog.md](skill-catalog.md), and the [research references](research-references.md) when external sources informed it.
6. Run `python3 scripts/build_marketplace.py`, then `bash scripts/validate-skills.sh` and `python3 scripts/eval_routing.py`.
7. Record the change in [CHANGELOG.md](../CHANGELOG.md).

Automated checks confirm structure and lexical routing, not behavioral quality. A Code Owner reviews every new or materially changed skill against this guide.
