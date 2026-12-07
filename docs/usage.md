# Using the Skills While Developing

Once the skills are installed (see [installation](installation.md)), you rarely need to name them. Agents read every installed skill's description and load the matching skill when your request fits it. This guide shows how to get the most out of that during day-to-day development.

## How activation works

| You do | What happens |
| --- | --- |
| Describe the task normally ("the checkout test is flaky in CI, fix it") | The agent matches the request to a description (`debugging`) and loads that skill's instructions. |
| Name the skill ("use the threat-modeling skill on this design") | Forces that skill when you know what you want. Works in every agent. |
| Claude Code slash command (`/debugging`, or `/skill-specs-core:debugging` for plugin installs) | Invokes the skill directly. |
| Add the project template below to `AGENTS.md` / `CLAUDE.md` | Tells the agent when to plan, review, and verify across tasks. |

Each skill tells the agent which skill to use instead when a task drifts out of scope (`Not for … (use x)`), so a single request can hand off to another skill naturally, without loading everything.

## Development workflows

These are the paths the skills are designed around. Each arrow is a hand-off the agent can make on its own; you can also prompt each step explicitly.

### New feature

```text
requirements-analysis → implementation-planning → domain skills → unit/integration-testing
→ code-review → threat-modeling (if trust boundaries change) → documentation → git-workflow
```

| Step | Example prompt |
| --- | --- |
| Clarify | "We need team invites. Turn this into requirements with acceptance criteria; ask only what changes the outcome." |
| Plan | "Plan the implementation for these requirements in this repo: affected modules, ordered steps, tests per step." |
| Build | "Implement step 1 of the plan." (Domain skills such as `api-design`, `database-design`, `react`, `authorization` activate as the code requires.) |
| Test | "Add tests for the invite flow: unit tests for token rules, an integration test against the real database." |
| Review | "Review my uncommitted changes before I open a PR." |
| Ship | "Write the commit message and PR description for these changes." |

### Bug fix

```text
debugging → unit-testing (regression test) → code-review → git-workflow
```

"Orders sometimes show the wrong total after editing. Find the root cause and fix it with a regression test."

### Refactor or legacy modernization

```text
refactoring (characterization tests first) → code-review
```

"Split `billing/service.ts` into smaller modules without changing behavior."

### Performance

```text
frontend-performance | query-performance | algorithmic-efficiency | scalability
```

Say what is slow and how you know: "The orders page LCP is 4.8s on mobile in field data" or "this query takes 2s at p95 with 30M rows".

### Production incident

```text
incident-response → deployment (rollback) → debugging → documentation (post-incident review)
```

"Checkout error rate jumped to 8% after the 14:05 deploy. Help me triage." The skill keeps the agent to read-only investigation until you authorize a specific mitigation.

### UI work

```text
ui-design → react | nextjs | react-native → accessibility → anti-ai-slop (critique pass)
```

"Build the settings page from this Figma frame using our tokens", then "audit it for accessibility", then "it looks generic; make it feel like our product".

### Infrastructure and delivery

```text
infrastructure-as-code | docker | ci-cd → deployment → observability
```

The skills never apply infrastructure changes, push images, or trigger deploys without your explicit go-ahead for a named target.

### LLM features and agent tooling

```text
llm-application-engineering | mcp-server-development | agent-skill-authoring
```

## What to expect from every skill

Every skill follows the same contract, so you can rely on it across domains:

- **Discovers before it decides.** It inspects your stack, versions, and conventions, and follows them.
- **Guardrails.** No destructive or external actions (database writes, pushes, deploys, infrastructure changes) without explicit authorization. Secrets are never printed or committed.
- **Verification.** Concrete checks: tests, builds, plans, measurements.
- **Report.** What changed, what was verified, and what was **not run**, so you know what to check yourself.

If an agent claims something passed that it did not run, the skill was not followed. Point it back to the skill's Report section.

## Project instructions template

Copy [`templates/AGENTS.md`](../templates/AGENTS.md) into your project as `AGENTS.md` (read by Codex, Gemini CLI, Cursor, Copilot, and others) or `CLAUDE.md` (Claude Code), then edit the commands section for your repository.

## Choosing what to install

Every installed skill adds its name and description (~130 tokens on average) to each session. Installing all 53 costs roughly 7k tokens of context per session, so install the categories you use (see [installation](installation.md#choosing-scope)). Codex limits its initial skill list to about 2% of context, so be selective there.

## Keeping skills current

- `scripts/install.py --update` updates unedited skills and leaves your customizations alone.
- Plugin installs: `/plugin marketplace update skill-specs`.
- Check the [changelog](../CHANGELOG.md) and [migration guide](migration-guide.md) for renames before updating.
