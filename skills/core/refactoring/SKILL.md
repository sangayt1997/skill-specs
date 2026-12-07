---
name: refactoring
description: Restructure existing code without changing its behavior, and modernize legacy systems safely - characterization tests as a safety net, small reversible steps, refactor commits kept separate from behavior changes, strangler fig and branch by abstraction for large migrations, tech-debt prioritization, dependency and framework upgrades, and codemods. Use for cleaning up messy or legacy code, extracting modules, untangling dependencies, major version upgrades, or paying down tech debt. Not for writing new code in a clean style (use `clean-code`) or reviewing a diff (use `code-review`).
---

# Refactoring

Change the structure of existing code while keeping its observable behavior identical, in steps small enough that each one is easy to review, verify, and revert. For larger modernizations, keep the system shippable throughout rather than attempting a long-lived rewrite.

The proof of a refactor is unchanged behavior under tests that would have caught a change. Without that safety net, you are editing, not refactoring.

## Working method

1. **State the goal.** What future change does this refactor enable or make cheaper, or what concrete pain does it remove? A refactor without a goal tends to sprawl.
2. **Map the territory.** Read the code, its callers (including reflection, serialization, configuration, plugins, and external consumers), existing tests, and repository conventions. Note public contracts that must not change.
3. **Establish a safety net.** Run the existing tests and record the baseline (including pre-existing failures). Where coverage is thin, add characterization tests that pin current behavior, including odd behavior, before touching structure.
4. **Plan a sequence of small steps.** Each step should be a named, mechanical transformation (extract function, move module, introduce parameter, inline, rename) that keeps tests green.
5. **Execute one step at a time.** Run the relevant tests after each step. Prefer IDE or tool-assisted refactorings and codemods over manual edits for mechanical changes.
6. **Keep behavior changes out.** If you find a bug, record it; fix it in a separate commit or change after the refactor, with its own test.
7. **Clean up** temporary shims, adapters, and dead code once callers have migrated and their absence is verified.

## Guardrails

- **MUST** preserve observable behavior: outputs, side effects, error types and messages that callers rely on, ordering, performance characteristics that matter, and public API shape, unless a behavior change is explicitly requested.
- **MUST** have a passing safety net before structural changes; if tests cannot be added, say so and reduce step size and scope accordingly.
- **MUST** keep refactoring and behavior changes in separate commits (and ideally separate PRs) so reviewers can verify each.
- **MUST NOT** change characterization tests to make them pass during a refactor; a changed expectation means behavior changed.
- **MUST NOT** broaden scope into an unrequested rewrite. Propose larger work instead of starting it.
- **MUST NOT** run codemods or bulk rewrites over the repository without reviewing a sample of the diff and confirming scope with the user when the change is large.
- **SHOULD** leave the system deployable after every step.
- **MAY** accept temporary duplication or adapters during a migration if they have a removal plan.

## Characterization tests

When legacy code lacks tests, capture what it does now, not what it should do:

- Call the code with representative and edge inputs, record actual outputs, and assert them. Golden-file or snapshot tests are acceptable here when reviewed.
- Pin side effects at seams: database writes, outgoing calls, files, events. Introduce a seam (parameter, interface, wrapper) if needed, using the smallest safe change.
- Mark surprising behavior with a comment and record it as a possible bug; do not fix it during the refactor.
- Prefer tests at a stable boundary that will survive the restructuring; tests coupled to the internals being refactored will break for the wrong reason.

## Large changes without a big-bang rewrite

- **Strangler fig:** route a slice of traffic or functionality to the new implementation behind an interception point (router, facade, proxy), migrate slice by slice, and delete the old code when nothing routes to it.
- **Branch by abstraction:** introduce an abstraction over the component to replace, move all callers to it, build the new implementation behind it, switch (optionally with a flag), then remove the old implementation and possibly the abstraction.
- **Parallel run / shadowing:** for high-risk logic, run old and new side by side, compare outputs, and switch only when differences are explained.
- **Expand and contract** for data and contracts: add the new form, migrate readers and writers, then remove the old form (use `migrations`).

Choose these over a rewrite when the system is in active use, behavior is poorly specified, or the team cannot freeze features. Rewrites are justified only when the existing code cannot be incrementally changed at acceptable cost - and even then, migrate incrementally.

## Prioritizing tech debt

Rank candidates by value, not by how ugly the code looks:

- **Change frequency x pain:** files that change often (from `git log` churn) and are hard to change (bugs, slow reviews, complexity) pay back first. Code that is ugly but stable rarely deserves attention.
- **Blocking:** debt that blocks a planned feature or upgrade.
- **Risk:** unsupported dependencies, security exposure, or fragile areas with frequent incidents.
- **Cost and reversibility:** prefer small, reversible wins; break large items into independently valuable steps.

Present a ranked list with evidence (churn, defect history, upcoming work) and a rough size; let the user decide what to fund.

## Dependency and framework upgrades

1. Inspect installed versions, the lockfile, and the target version. Read the version-matched official migration guide and changelog for every major version crossed.
2. Upgrade one major version or one dependency group at a time; avoid combining upgrades with feature work.
3. Prefer official codemods and migration tools; review their output.
4. Address deprecation warnings before the version that removes the deprecated API.
5. Run the full build, type check, and tests; check runtime behavior for changes that tests may not catch (defaults, serialization, timing).
6. For supply-chain concerns (use `dependency-security`); for pipeline changes (use `ci-cd`).

## Codemods and bulk changes

Use AST-based tools (language-specific codemod frameworks, IDE refactorings, structural search and replace) rather than regex for code transformations. Run on a small sample first, inspect the diff, handle edge cases explicitly, then apply broadly. Commit the codemod output separately from any manual fix-ups, and keep the codemod script or command in the commit message or PR so it can be rerun.

## Anti-patterns

- Refactoring without tests and verifying by reading.
- Mixing a rename across 80 files with a logic change in one of them.
- Long-lived refactor branches that drift from main and end in a painful merge.
- Introducing abstractions for hypothetical future needs during a cleanup (use `clean-code`).
- "While I'm here" edits that expand the diff beyond the stated goal.
- Deleting "dead" code without checking dynamic references, configuration, or external consumers.

## Verification

- Baseline and final test results match (same passes; pre-existing failures unchanged and noted).
- Characterization tests unchanged and passing.
- Type checker, linter, and build pass.
- Diff reviewed for accidental behavior changes: changed conditions, error handling, default values, ordering, or public signatures.
- For upgrades: deprecation warnings addressed or listed; runtime smoke check performed or recommended.

## Report

Summarize the goal, the sequence of transformations performed, the safety net used (existing vs. added tests), verification commands and results, any suspected bugs discovered but not fixed, remaining shims or follow-up steps. Separate checks actually run (with results) from checks not run or only recommended; never claim behavior was preserved without having run the safety net.
