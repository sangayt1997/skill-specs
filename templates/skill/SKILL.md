---
name: skill-name
description: State the capability in one clause. Use when (concrete situations, symptoms, artifacts, and words users type). Not for (nearest confusable task) (use other-skill).
---

# Skill Title

One to three sentences describing the outcome this skill produces. Delete every instruction in this template that does not change an agent's decisions for this domain.

## Working method

1. Discover the project's existing stack, versions, conventions, and constraints relevant to this task.
2. ...
3. Verify the result and report.

## Guardrails

- **MUST** ... (correctness, safety, compatibility, authorization boundaries)
- **SHOULD** ... (strong defaults with justified exceptions)
- **MUST NOT** claim a check passed unless it was run.

## Domain section

Decision criteria, trade-offs, and common failure modes. Prefer checks an agent can perform over general advice.

<!-- Optional: move material needed only in some runs into references/<topic>.md and link it here with a sentence that says when to read it. -->

## Verification

How to prove the result, proportional to risk.

## Report

What to hand back. Separate checks actually run (with results) from checks not run or only recommended; never claim verification that was not performed.
