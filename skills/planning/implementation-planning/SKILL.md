---
name: implementation-planning
description: Turn agreed requirements into a codebase-grounded technical spec and an ordered, executable plan - inspect the code first, map affected modules, contracts, and data, compare design options, then break work into small verifiable steps with files, tests, done-criteria, risks, rollback, migrations, and feature flags. Use when asked to plan a feature, write a tech spec or RFC for a change, break down a ticket, or decide how to build it. Not for clarifying what to build (use `requirements-analysis`) or greenfield architecture (use `system-design`).
---

# Implementation Planning

Produce a plan that another engineer or agent could execute step by step in this specific codebase, with each step leaving the system working and verifiable. The plan names the real files, contracts, and data it touches, picks a design with explicit trade-offs, and says where to pause for a human decision.

A plan is only as good as its grounding. Read the code before proposing structure; a plan written from the ticket alone is a guess.

## Working method

1. **Confirm the requirements.** Restate the goal and acceptance criteria in a few lines. If they are ambiguous or missing in ways that change the design, stop and ask (use `requirements-analysis`); do not plan around a guess.
2. **Inspect the codebase.** Read repository guidance (README, CONTRIBUTING, agent instructions), the stack and versions, build/test commands, and the directories where the change lands. Find the closest existing feature that does something similar and follow its pattern.
3. **Map the impact.** Entry points, modules, public interfaces, data models and migrations, configuration, background jobs, events, permissions, telemetry, docs, and tests that will change or must stay compatible. Note callers you found with search, and say where search may be incomplete (reflection, dynamic dispatch, external consumers).
4. **Choose a design.** For non-trivial changes, outline two or three options with trade-offs and recommend one. For obvious changes, state the approach in a sentence and move on.
5. **Sequence the work** into small steps that each compile, pass tests, and could be reviewed or reverted alone.
6. **Plan safety.** Risks, rollback, data migration strategy, feature flags, compatibility windows, and observability for rollout.
7. **Mark decision points** where the executor must stop and confirm with the user.
8. **Write the plan** using [assets/plan-template.md](assets/plan-template.md) when the change spans several steps or people; use a short inline list for small changes.

## Guardrails

- **MUST** base file paths, function names, and commands on what exists in the repository. Mark anything new as new, and never cite a file you did not verify.
- **MUST** keep every step independently verifiable: a specific test, command, or observable check, plus done-criteria.
- **MUST** identify irreversible or externally visible actions (data migrations, deletes, public API changes, sends, deploys) and require explicit user confirmation before them.
- **MUST NOT** silently expand scope. Record adjacent refactors or fixes as optional follow-ups; include them only if the change is unsafe without them.
- **MUST NOT** claim estimates, test results, or performance numbers that were not measured.
- **SHOULD** prefer extending established patterns over introducing new frameworks, layers, or dependencies.
- **SHOULD** separate preparatory refactoring from behavior change (use `refactoring`).
- **MAY** skip the formal template for changes that fit in one or two steps.

## Design options and trade-offs

Compare options on criteria that matter for this change: fit with existing architecture, blast radius, reversibility, migration cost, performance at the stated load, operational burden, testability, and time to first value. A short table works well. Recommend one and state what would make you choose differently.

When the change introduces a new service, datastore, cross-team contract, or significant scaling concern, escalate (use `system-design`). For detailed work on endpoints (use `api-design`), schemas (use `database-design`), or schema changes (use `migrations`), rather than re-deriving it here.

## Sequencing steps

Good steps are thin vertical or preparatory slices, ordered so the system stays deployable:

1. Preparatory refactors with no behavior change.
2. Additive schema and contract changes (new columns, optional fields, new endpoints) that old code tolerates.
3. New behavior behind a flag or unused path, with tests.
4. Wiring, backfill, and enabling the path.
5. Removal of old paths, flags, and compatibility shims, scheduled after the rollout is verified.

For each step record:

- **Goal** - one sentence.
- **Files** - existing paths to modify, new paths to create.
- **Change** - what changes in behavior or structure.
- **Verification** - the test to add or run, and the command.
- **Done when** - observable criteria.
- **Depends on** - prior steps, if not strictly linear.

A step that touches many unrelated modules, has no test, or cannot be reverted alone is too big - split it. A step like "implement the feature" is not a step.

## Risk, rollback, and rollout

- **Data:** use expand/contract for schema changes; backfills must be resumable and idempotent; state whether rollback loses data (use `migrations`).
- **Compatibility:** consider mixed versions during deploy (old code with new schema, old clients with new API).
- **Flags:** use a feature flag when the change is risky, user-visible, needs gradual rollout, or must ship before it is complete. Name the flag, its default, and when it is removed.
- **Observability:** say which logs, metrics, or alerts confirm the change works in production (use `observability`).
- **Rollback:** for each risky step, say how to undo it and what cannot be undone.

## When to stop and confirm

The plan should tell the executor to pause and ask the user when:

- a requirement turns out to be ambiguous or conflicts with existing behavior;
- the chosen design proves unworkable or needs a materially different approach;
- a step would change a public contract, delete data, run a migration against shared environments, or touch production;
- scope must grow beyond the plan to keep the change correct;
- tests reveal pre-existing failures that block verification.

## Verification

Check the plan itself before handing it back:

- Every acceptance criterion maps to at least one step and its test.
- Every referenced file and command was verified to exist, or is marked new.
- Steps are ordered so each leaves the build green; no step depends on a later one.
- Risky steps have rollback notes; irreversible steps have confirmation points.
- Open questions are listed, not buried in steps.

## Report

Hand back: a summary of the approach and why; the impact map; the options considered (when non-trivial); the ordered steps; risks, rollback, and rollout notes; decision points; open questions; and optional follow-ups. State what you inspected in the codebase and what you could not confirm (for example, external consumers or production data shape). Separate checks actually run while planning (searches, builds, test commands, with results) from checks not run that the plan only prescribes; never present a planned test as passing.
