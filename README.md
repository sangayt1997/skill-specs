# Skill Specs

> Portable, evidence-based software engineering skills for AI coding agents. 

`skill-specs` is a collection of 53 [Agent Skills](https://agentskills.io/specification) covering the software development lifecycle, from requirements and architecture through implementation, testing, security, delivery, and operations. Each skill gives an agent a concrete working method, guardrails, and verification steps, and states which neighboring skill to use instead when a task is out of scope.

The skills work in Claude Code, OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot, and other agents that support the format. See the [compatibility matrix](docs/compatibility.md) for what was verified and how.

## Install

```text
# Claude Code: one plugin per category
/plugin marketplace add sangayt1997/skill-specs
/plugin install skill-specs-core@skill-specs
```

```bash
# Any agent, via the skills CLI
npx skills add sangayt1997/skill-specs --skill debugging --skill code-review

# Any agent, no Node: never overwrites skills you have edited
python3 scripts/install.py --dest .agents/skills --category core --category quality
```

<details>
<summary>Claude Code: install lines for every category</summary>

```text
/plugin install skill-specs-planning --marketplace sangayt1997/skill-specs
/plugin install skill-specs-core --marketplace sangayt1997/skill-specs
/plugin install skill-specs-architecture --marketplace sangayt1997/skill-specs
/plugin install skill-specs-frontend --marketplace sangayt1997/skill-specs
/plugin install skill-specs-design --marketplace sangayt1997/skill-specs
/plugin install skill-specs-mobile --marketplace sangayt1997/skill-specs
/plugin install skill-specs-backend --marketplace sangayt1997/skill-specs
/plugin install skill-specs-database --marketplace sangayt1997/skill-specs
/plugin install skill-specs-quality --marketplace sangayt1997/skill-specs
/plugin install skill-specs-security --marketplace sangayt1997/skill-specs
/plugin install skill-specs-devops --marketplace sangayt1997/skill-specs
/plugin install skill-specs-ai --marketplace sangayt1997/skill-specs
```

The one-step `--marketplace` form needs Claude Code 2.1.275 or later. On older versions, run `/plugin marketplace add sangayt1997/skill-specs` first, then `/plugin install skill-specs-<category>@skill-specs`.

</details>

Install only the categories you need, because every installed skill adds its description to the agent's context. Full options are in [docs/installation.md](docs/installation.md). Upgrading from 1.x? See the [migration guide](docs/migration-guide.md).

## Skills

Full descriptions and example prompts are in the [skill catalog](docs/skill-catalog.md).

| Category | Skill | Use for |
| --- | --- | --- |
| Planning | [`requirements-analysis`](skills/planning/requirements-analysis/SKILL.md) | Turning vague requests into testable requirements and acceptance criteria |
| Planning | [`implementation-planning`](skills/planning/implementation-planning/SKILL.md) | Technical specs and ordered, verifiable implementation plans |
| Core | [`algorithmic-efficiency`](skills/core/algorithmic-efficiency/SKILL.md) | Avoiding needless computational, query, and round-trip cost |
| Core | [`clean-code`](skills/core/clean-code/SKILL.md) | Readable, cohesive code with proportionate abstraction |
| Core | [`code-review`](skills/core/code-review/SKILL.md) | Severity-ordered, evidence-backed review of diffs and code |
| Core | [`debugging`](skills/core/debugging/SKILL.md) | Systematic root-cause analysis and verified fixes |
| Core | [`documentation`](skills/core/documentation/SKILL.md) | Accurate READMEs, guides, references, ADRs, runbooks |
| Core | [`error-handling`](skills/core/error-handling/SKILL.md) | Predictable failure, retry, and recovery semantics |
| Core | [`git-workflow`](skills/core/git-workflow/SKILL.md) | Commits, branches, pull requests, and release notes |
| Core | [`refactoring`](skills/core/refactoring/SKILL.md) | Behavior-preserving restructuring and legacy modernization |
| Core | [`typescript`](skills/core/typescript/SKILL.md) | Type-safe TypeScript modeling and configuration |
| Architecture | [`distributed-systems`](skills/architecture/distributed-systems/SKILL.md) | Correctness under partial failure, messaging, and replication |
| Architecture | [`modular-design`](skills/architecture/modular-design/SKILL.md) | Cohesive modules and controlled dependencies |
| Architecture | [`scalability`](skills/architecture/scalability/SKILL.md) | Capacity, bottlenecks, and overload behavior as load grows |
| Architecture | [`system-design`](skills/architecture/system-design/SKILL.md) | System-level design from requirements to operations |
| Frontend | [`accessibility`](skills/frontend/accessibility/SKILL.md) | WCAG-aligned semantics, keyboard, focus, and assistive tech |
| Frontend | [`frontend-architecture`](skills/frontend/frontend-architecture/SKILL.md) | Feature boundaries, rendering strategy, and delivery topology |
| Frontend | [`frontend-performance`](skills/frontend/frontend-performance/SKILL.md) | Core Web Vitals and measured user-perceived speed |
| Frontend | [`internationalization`](skills/frontend/internationalization/SKILL.md) | i18n/l10n: messages, plurals, Intl formatting, RTL |
| Frontend | [`nextjs`](skills/frontend/nextjs/SKILL.md) | Version-appropriate Next.js routing, rendering, and caching |
| Frontend | [`react`](skills/frontend/react/SKILL.md) | Components, hooks, effects, and state ownership |
| Frontend | [`seo`](skills/frontend/seo/SKILL.md) | Search intent, metadata, structured data, crawl and index |
| Frontend | [`state-management`](skills/frontend/state-management/SKILL.md) | State ownership across component, URL, server cache, stores |
| Design | [`anti-ai-slop`](skills/design/anti-ai-slop/SKILL.md) | Replacing generic, template-like UI with product-specific design |
| Design | [`ui-design`](skills/design/ui-design/SKILL.md) | Design tokens, type and color systems, hierarchy, UI audits |
| Mobile | [`react-native`](skills/mobile/react-native/SKILL.md) | React Native and Expo performance, offline, native, release |
| Backend | [`api-design`](skills/backend/api-design/SKILL.md) | Stable REST, RPC, GraphQL, and event API contracts |
| Backend | [`authentication`](skills/backend/authentication/SKILL.md) | Identity, sessions, federation, and account recovery |
| Backend | [`authorization`](skills/backend/authorization/SKILL.md) | Deny-by-default access control and policy testing |
| Backend | [`backend-architecture`](skills/backend/backend-architecture/SKILL.md) | Server-side domains, layering, data access, background jobs |
| Backend | [`caching`](skills/backend/caching/SKILL.md) | Cache keys, freshness, invalidation, and failure modes |
| Backend | [`concurrency`](skills/backend/concurrency/SKILL.md) | Safe, bounded concurrent and async work |
| Database | [`database-design`](skills/database/database-design/SKILL.md) | Schemas, keys, constraints, and data lifecycle |
| Database | [`migrations`](skills/database/migrations/SKILL.md) | Production-safe schema and data migrations |
| Database | [`query-performance`](skills/database/query-performance/SKILL.md) | Query plans, N+1 access, and index design |
| Database | [`sql`](skills/database/sql/SKILL.md) | Correct, secure SQL and transaction semantics |
| Quality | [`testing`](skills/quality/testing/SKILL.md) | Risk-based test strategy and quality gates |
| Quality | [`unit-testing`](skills/quality/unit-testing/SKILL.md) | Fast, deterministic, behavior-focused unit tests |
| Quality | [`integration-testing`](skills/quality/integration-testing/SKILL.md) | Tests across real databases, brokers, and services |
| Quality | [`e2e-testing`](skills/quality/e2e-testing/SKILL.md) | Small, resilient suites for critical user journeys |
| Security | [`threat-modeling`](skills/security/threat-modeling/SKILL.md) | Data-flow diagrams, STRIDE/LINDDUN, mitigations with owners |
| Security | [`secure-coding`](skills/security/secure-coding/SKILL.md) | Safe input/output handling, secrets, and least privilege in code |
| Security | [`api-security`](skills/security/api-security/SKILL.md) | OWASP API risks: object/property authorization, abuse, SSRF |
| Security | [`dependency-security`](skills/security/dependency-security/SKILL.md) | Supply-chain trust, lockfiles, SBOMs, vulnerability triage |
| DevOps | [`ci-cd`](skills/devops/ci-cd/SKILL.md) | Least-privilege, reproducible pipelines and provenance |
| DevOps | [`deployment`](skills/devops/deployment/SKILL.md) | Progressive rollout, health verification, and rollback |
| DevOps | [`docker`](skills/devops/docker/SKILL.md) | Minimal, reproducible, non-root container images |
| DevOps | [`infrastructure-as-code`](skills/devops/infrastructure-as-code/SKILL.md) | Terraform/OpenTofu, Pulumi, CloudFormation, Kubernetes manifests |
| DevOps | [`observability`](skills/devops/observability/SKILL.md) | SLOs, metrics, logs, traces, and actionable alerts |
| DevOps | [`incident-response`](skills/devops/incident-response/SKILL.md) | Triage, mitigation, communication, and post-incident review |
| AI | [`llm-application-engineering`](skills/ai/llm-application-engineering/SKILL.md) | Prompts, context, RAG, tool calling, guardrails, evals, cost |
| AI | [`agent-skill-authoring`](skills/ai/agent-skill-authoring/SKILL.md) | Writing and reviewing SKILL.md, AGENTS.md, and agent instructions |
| AI | [`mcp-server-development`](skills/ai/mcp-server-development/SKILL.md) | Building secure Model Context Protocol servers and tools |

## Use while developing

After installing, describe tasks normally and the matching skill activates. Name a skill to force it. [docs/usage.md](docs/usage.md) has development workflows (feature, bug, refactor, incident, UI, infrastructure) with example prompts. [templates/AGENTS.md](templates/AGENTS.md) is a drop-in project instructions file that tells agents when to plan, verify, and stop for approval.

## How the skills fit together

Skills are independent and refer to each other by name instead of duplicating rules. A typical feature flows through `requirements-analysis` → `implementation-planning` → domain skills → `unit-testing` → `code-review` → `threat-modeling` (when trust boundaries change) → `documentation` → `git-workflow`. Ownership rules for overlapping areas are in [docs/architecture.md](docs/architecture.md).

## Quality

Every skill has trigger and behavioral evals in [`tests/evals/`](tests/evals/). Three tiers of checks are described in [docs/evaluation.md](docs/evaluation.md):

```bash
bash scripts/validate-skills.sh          # structure and spec compliance (CI)
python3 scripts/eval_routing.py          # description routing proxy (CI)
python3 scripts/eval_behavior.py --help  # with/without-skill comparison using your agent CLI
```

Recorded results, and the agents that have not been evaluated, are listed in [docs/evaluation.md](docs/evaluation.md#recorded-results).

## Repository

| Path | Contents |
| --- | --- |
| `skills/` | Skills grouped by category |
| `tests/evals/` | Per-skill trigger prompts and scenarios |
| `scripts/` | Validation, evaluation, catalog generation, and installation (Python standard library) |
| `docs/` | [Usage](docs/usage.md), [authoring guide](docs/skill-authoring-guide.md), [catalog](docs/skill-catalog.md), [compatibility](docs/compatibility.md), [evaluation](docs/evaluation.md), [architecture](docs/architecture.md), [research](docs/research.md), [research references](docs/research-references.md), [attributions](docs/attributions.md) |
| `templates/` | [Skill template](templates/skill/SKILL.md) and [project AGENTS.md template](templates/AGENTS.md) |
| [`AGENTS.md`](AGENTS.md) | Instructions for agents working on this repository |

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [skill authoring guide](docs/skill-authoring-guide.md). Report security concerns privately according to [SECURITY.md](SECURITY.md). Community: [Code of Conduct](CODE_OF_CONDUCT.md), [Governance](GOVERNANCE.md), [Support](SUPPORT.md).

## License

[MIT](LICENSE). All skill text is original; see [attributions](docs/attributions.md).
