# Architecture

## Layout

```text
skill-specs/
├── skills/<category>/<skill>/     # the product: portable Agent Skills
│   ├── SKILL.md
│   └── references/ | assets/      # only where a skill needs on-demand detail
├── tests/evals/<skill>.json       # trigger prompts, near-misses, behavioral scenarios
├── tests/fixtures/                # small repos copied in for behavioral scenarios
├── scripts/
│   ├── validate_skills.py         # tier-1 structural validation (stdlib)
│   ├── validate-skills.sh         # CI entry point (validator + marketplace freshness)
│   ├── eval_routing.py            # tier-2 lexical routing + collision check (stdlib)
│   ├── eval_behavior.py           # tier-3 with/without-skill runner (agent-neutral)
│   ├── build_marketplace.py       # generates .claude-plugin/marketplace.json
│   ├── build_catalog.py           # generates docs/skill-catalog.md
│   └── install.py                 # no-overwrite installer for any agent
├── .claude-plugin/marketplace.json  # generated; one plugin per category
├── templates/skill/SKILL.md
├── docs/                          # authoring guide, catalog, compatibility, evaluation, research
├── AGENTS.md                      # instructions for agents editing this repo
└── VERSION, CHANGELOG.md
```

## Decisions

### D1. Keep categorized paths; install skills flat

Categories (`skills/core/debugging`) keep a 53-skill repository navigable and map directly to installable plugin groups. Agents discover skills one level below their skills root, so every install method copies the skill directory itself. `npx skills` searches three levels deep and the marketplace lists explicit paths, so neither needs a flat layout. Skill names are globally unique (validator-enforced), so flattening never collides.

### D2. Relax the single-file rule to the spec's optional directories

1.x required each skill to be exactly one file. The Agent Skills spec and the best-performing benchmarks use on-demand `references/` to keep the always-loaded body small. 2.0 allows `references/`, `assets/`, and `scripts/`, but only when every file is linked from `SKILL.md` with a "when to read" sentence (validator-enforced). Existing skills were not split, because none exceed the 500-line limit and splitting would add churn without measured benefit.

### D3. Portable frontmatter only

Only `name` and `description` are used. Platform extensions (`disable-model-invocation`, `context: fork`, `agents/openai.yaml`) behave differently or not at all across agents, so they are left to the installer's own configuration. This keeps one source of truth with identical behavior everywhere.

### D4. Descriptions carry responsibility boundaries

Every description ends with `Not for … (use x)`. With 53 skills, the main failure mode is a neighbor activating instead of the right skill; explicit hand-offs plus `should_not_trigger` evals make the boundaries testable.

### D5. Composition by reference, never by dependency

Skills name related skills (`use threat-modeling`) instead of copying their rules or requiring them to load. Each skill works alone; agents load neighbors only when the task reaches them. This avoids circular activation and duplicated context. Typical flows:

```text
Feature:   requirements-analysis → implementation-planning → (system-design | modular-design)
           → implementation with domain skills → unit/integration-testing → code-review
           → threat-modeling / secure-coding (when trust boundaries change) → documentation → git-workflow
Bug:       debugging → unit-testing (regression test) → code-review → git-workflow
Incident:  incident-response → deployment (rollback) → debugging → documentation (post-incident review)
Legacy:    refactoring (characterization tests first) → code-review
UI:        ui-design → react / nextjs / react-native → accessibility → anti-ai-slop (critique pass)
```

Ownership rules where skills overlap:

| Question | Owner | Not |
| --- | --- | --- |
| Why is this broken? | `debugging` | `incident-response` coordinates live production impact |
| Is this diff safe to merge? | `code-review` | `debugging`, `refactoring` |
| Restructure without behavior change | `refactoring` | `clean-code` governs how new code reads |
| What could an attacker do to this design? | `threat-modeling` | `secure-coding` implements the controls |
| Slow query or missing index | `query-performance` | `algorithmic-efficiency` for in-code complexity |
| Visual system, tokens, UI audit | `ui-design` | `anti-ai-slop` critiques generic look; `accessibility` owns WCAG |
| Tool calling inside an LLM app | `llm-application-engineering` | `mcp-server-development` exposes tools over MCP |
| Author/review a manifest or Terraform | `infrastructure-as-code` | `deployment` executes rollouts |

### D6. Generated artifacts, checked in CI

`marketplace.json` and `docs/skill-catalog.md` are generated from the skills tree and checked for staleness, so catalogs never drift from reality.

### D7. Standard library only

All tooling is Python 3.9+ standard library or Bash. No dependency installation is needed to validate, evaluate, or install, which keeps the supply-chain surface at zero.

## Versioning

`VERSION` holds the repository's semantic version, also stamped into marketplace plugins. Removing or renaming a skill is a major change; adding a skill or materially changing behavior is minor; wording fixes are patches. Every release is recorded in [CHANGELOG.md](../CHANGELOG.md), with renames in the [migration guide](migration-guide.md).
