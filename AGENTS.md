# AGENTS.md

Instructions for AI coding agents working **on this repository**. (To use the skills in another project, see [docs/installation.md](docs/installation.md).)

## What this repo is

A collection of portable Agent Skills at `skills/<category>/<skill>/SKILL.md`, plus evals in `tests/evals/` and standard-library tooling in `scripts/`. The normative standard is [docs/skill-authoring-guide.md](docs/skill-authoring-guide.md). Read it before editing any skill.

## Commands

```bash
bash scripts/validate-skills.sh              # must pass before you finish
python3 scripts/eval_routing.py --verbose    # check descriptions still route
python3 scripts/build_marketplace.py         # after adding/moving/removing a skill
python3 scripts/build_catalog.py             # after changing any description
```

`scripts/eval_behavior.py` calls external model CLIs and costs money; run it only when asked.

## Rules

- Keep frontmatter to `name` and `description`. The name must equal the directory.
- Every skill must meet the production-readiness contract (authoring guide section 5a): a Guardrails section, a concrete Verification section, and a final Report section that separates checks run from checks not run, all within ~5,000 body tokens.
- Keep `SKILL.md` under 500 lines. Put mode-specific detail in `references/` and link it with a sentence saying when to read it.
- When you add, rename, merge, or remove a skill, update together: the skill, `tests/evals/<name>.json`, `README.md`, the generated catalog and marketplace, `docs/research-references.md` (if sources informed it), `CHANGELOG.md`, and `docs/migration-guide.md` for renames and removals.
- When you change a description, check the neighbors named in its `Not for` clause still point back, and rerun the routing eval.
- Write original text. Do not copy external skills (see [docs/attributions.md](docs/attributions.md)).
- Skills must not instruct agents to perform destructive or external actions without explicit authorization, expose secrets, or claim unrun verification.
- Do not commit, push, or tag unless the user asks. Do not edit `.github/CODEOWNERS` or the license.
- Do not record evaluation results you did not actually run.
