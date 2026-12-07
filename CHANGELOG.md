# Changelog

All notable changes are recorded here. The project follows [Semantic Versioning](https://semver.org/): removing or renaming a skill is major, adding a skill or materially changing behavior is minor, and wording fixes are patches.

## [2.1.0] — 2026-12-07

Production-readiness pass across all 53 skills.

### Added

- Production-readiness contract (`docs/skill-authoring-guide.md` section 5a), enforced by the validator. Every skill must have:
  - a Guardrails section;
  - a concrete Verification section;
  - a final Report section that separates checks run from checks not run;
  - a body within the ~5,000-token budget;
  - valid `(use skill)` hand-offs.
- `docs/usage.md`: development workflows (feature, bug, refactor, performance, incident, UI, infrastructure, AI) with example prompts.
- `templates/AGENTS.md`: a drop-in project instructions file for consumer repositories.
- Behavioral eval fixtures: `tests/fixtures/flaky-order-test`, `legacy-pricing`, `typescript-api-client`.
- `scripts/eval_behavior.py`: `--jobs` for parallel runs, `--skill all`, per-run error capture, and an overall summary row.

### Changed

- Skills updated to the contract:
  - explicit authorization guardrails for destructive or external actions (for example image pushes, release triggers, database writes, alert-routing changes);
  - concrete, domain-specific verification steps;
  - body pointers to the new skills that now own adjacent topics.
- Over-budget skills (`nextjs`, `state-management`) were trimmed, and near-budget skills moved mode-specific detail into `references/`.

## [2.0.0] — 2026-12-07

Repository revamp based on an audit of all skills and benchmarking against the Agent Skills specification and widely used skill repositories ([research](docs/research.md)). Upgrade notes are in the [migration guide](docs/migration-guide.md).

### Added

- 15 skills covering lifecycle gaps found in the audit:
  - planning: `requirements-analysis`, `implementation-planning`;
  - core: `debugging`, `refactoring`, `git-workflow`, `typescript`;
  - frontend: `internationalization`;
  - design: `ui-design`;
  - mobile: `react-native`;
  - security: `threat-modeling`;
  - devops: `infrastructure-as-code`, `incident-response`;
  - ai: `llm-application-engineering`, `agent-skill-authoring`, `mcp-server-development`.
- New categories: `planning`, `design`, `mobile`, `ai`.
- Evals for every skill (`tests/evals/*.json`): trigger prompts, near-miss prompts with the better skill named, and behavioral scenarios.
- `scripts/eval_routing.py`: a deterministic routing proxy plus a description-collision report, run in CI.
- `scripts/eval_behavior.py`: an agent-neutral runner that compares output with and without a skill.
- Installation:
  - a generated Claude Code marketplace (`.claude-plugin/marketplace.json`) with one plugin per category;
  - documented `npx skills` and Gemini CLI paths;
  - `scripts/install.py`, which never overwrites a locally edited skill.
- Docs: `AGENTS.md`, `docs/skill-authoring-guide.md`, `docs/skill-catalog.md` (generated), `docs/architecture.md`, `docs/compatibility.md` (verified matrix), `docs/evaluation.md`, `docs/research.md`, `docs/migration-guide.md`, `docs/attributions.md`, and a real `docs/installation.md`.
- `VERSION` file.

### Changed

- Every existing description now names concrete triggers and ends with `Not for … (use x)` hand-offs to neighboring skills.
- Skills may now include `references/`, `assets/`, and `scripts/`, per the Agent Skills spec, as long as `SKILL.md` links to each one.
- `seo` moved from `core` to `frontend`, and `anti-ai-slop` moved from `frontend` to `design`. Names are unchanged.
- The validator was rewritten in standard-library Python. It now also enforces spec limits, portable frontmatter, the 500-line limit, reachable resources, links, eval presence, and catalog and marketplace freshness. `bash scripts/validate-skills.sh` remains the entry point.
- `docker`: fixed workflow step capitalization.

### Merged

- `indexing` was merged into `query-performance`, because both used the same evidence workflow and competed for the same prompts.

### Removed

- `specs/` (four documents) and `docs/creating-a-skill.md`, consolidated into `docs/skill-authoring-guide.md`.
- `docs/getting-started.md` and `docs/contributing.md`, folded into `README.md` and `CONTRIBUTING.md`.
- `examples/custom-skill/`, a fictional example now superseded by the template and the real skills.

## [1.x] — pre-2.0 (untagged)

- Initial collection of 39 single-file skills across core, frontend, backend, database, architecture, quality, security, and devops.
