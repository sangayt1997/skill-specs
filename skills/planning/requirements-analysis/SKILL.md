---
name: requirements-analysis
description: Turn vague product requests, feature ideas, tickets, or stakeholder asks into clear, testable requirements - problem and outcome framing, scope and non-goals, user stories with acceptance criteria, non-functional requirements, constraints, assumptions, open questions, and a PRD-lite. Use when someone says "we need X", asks to write a PRD, spec a feature, define acceptance criteria, or clarify what to build. Not for technical design (use `system-design`) or task breakdown in a codebase (use `implementation-planning`).
---

# Requirements Analysis

Produce a short, unambiguous statement of what must be true when the work is done, so that engineers can design it and testers can verify it without guessing. The output is a PRD-lite: problem, users, outcomes, scope, acceptance criteria, quality attributes, constraints, and the decisions still open.

Requirements describe observable behavior and outcomes, not implementation. If you find yourself choosing tables, endpoints, or libraries, stop - that belongs to `system-design` or `implementation-planning`.

## Working method

1. **Collect what already exists.** Read the request, linked tickets, designs, prior specs, support issues, analytics, and the current product behavior (run it or read the code paths if available). Note the vocabulary the domain already uses.
2. **Restate the problem.** Write one paragraph: who is affected, what they cannot do or what goes wrong today, why it matters now, and how we will know it improved. If you cannot write this, the request is not ready - ask.
3. **Identify users and contexts.** Primary and secondary actors, permissions or roles, device/channel, frequency, and any admin, support, or operator actors that are easy to forget.
4. **Draw the scope line.** List in-scope capabilities, explicit non-goals, and deferred items. Non-goals are as important as goals: they prevent scope creep and settle arguments early.
5. **Write requirements as stories plus acceptance criteria.** Cover the main path, then edge, error, empty, permission, and concurrency cases. Each criterion must be checkable by someone who was not in the room.
6. **Add non-functional requirements** only where they change design or testing, with numbers when possible.
7. **Record constraints, assumptions, dependencies, and open questions.** Flag feasibility or risk concerns for engineering to confirm.
8. **Ask clarifying questions** that block correctness (see below), propose defaults for the rest, and produce the PRD-lite.

## Guardrails

- **MUST** keep requirements testable: every acceptance criterion has an observable outcome, not "works well" or "is intuitive".
- **MUST** separate facts from assumptions. Label anything inferred, and never present an invented metric, user quote, legal requirement, or deadline as given.
- **MUST** surface conflicts between stakeholders or between the request and existing behavior instead of silently picking a side.
- **MUST NOT** expand scope beyond the request. Put good-but-unrequested ideas under "Deferred / ideas", clearly marked.
- **MUST NOT** prescribe implementation (schemas, frameworks, endpoints) unless it is a genuine external constraint; then list it under Constraints with its source.
- **SHOULD** prefer the smallest scope that delivers the stated outcome, and say what a phase 2 would add.
- **SHOULD** reuse existing domain terms; define any new term once in a glossary line.
- **MAY** proceed on stated assumptions when a question is low-impact and the user prefers speed.

## When to ask, and when to assume

Ask a question only when different answers lead to materially different scope, behavior, cost, or risk. Batch questions, number them, and offer a recommended default for each so the user can reply "defaults are fine".

Good questions: "Should deleted items be recoverable? (Default: soft-delete for 30 days.)"; "Is this for all tenants or behind an opt-in? (Default: opt-in flag.)"; "What happens to in-flight orders when a price changes?"

Do not ask about things you can learn from the codebase, the existing product, or the ticket; do not ask about cosmetic preferences that design will resolve anyway.

Useful discovery angles when the request is thin:

- Trigger: what event or user intent starts this?
- Outcome: what does success look like for the user and for the business? Which metric moves?
- Today: how is this done now (workaround, manual process, competitor)?
- Boundaries: who must not be able to do this? What data is sensitive?
- Failure: what happens when inputs are invalid, dependencies are down, or two people act at once?
- Lifecycle: create, read, update, delete, archive, export, audit - which apply?
- Rollout: who gets it first, is it reversible, does anything need migrating?

## Writing acceptance criteria

Use user stories for intent and acceptance criteria for verification:

```text
As a <role>, I want <capability> so that <outcome>.

AC1  Given a workspace admin on the Members page
     When they invite an email that already belongs to a member
     Then no invitation is sent and the form shows "Already a member"
AC2  Given an invitation older than 7 days
     When the invitee opens the link
     Then they see an expiry message and an option to request a new invite
```

- Use Given/When/Then where state and sequence matter; use a plain checklist or a rules table for simple validations or many input combinations.
- One behavior per criterion. If a criterion contains "and" across two outcomes, split it.
- State concrete values: limits, durations, formats, roles, error messages when they are part of the contract.
- Cover negative paths: unauthorized, invalid input, not found, duplicate, timeout, partial failure.
- Avoid UI-implementation wording ("click the blue button") unless the UI itself is the requirement.

Common failure modes: criteria that restate the story; criteria only for the happy path; ambiguous words ("fast", "secure", "user-friendly", "appropriate", "etc."); hidden decisions embedded as assumptions; and requirements that cannot be verified without access nobody has.

## Non-functional requirements

Include only the quality attributes that matter for this feature, each with a measurable target or a clear reference:

- performance (for example p95 latency under stated load), capacity, and data volume;
- availability and degradation behavior when dependencies fail;
- security, privacy, data retention, and audit needs (use `threat-modeling` for risky surfaces);
- accessibility level and supported locales (use `accessibility`; use `internationalization`);
- compatibility: browsers, devices, API versions, backward compatibility;
- observability needs: what must be measurable to confirm the outcome.

If a target is unknown, write the question and a proposed default rather than an invented number.

## Feasibility and risk flags

You are not designing the solution, but you should flag what engineering must confirm: dependence on third parties, data that may not exist, irreversible operations, migrations, regulatory exposure, cross-team ownership, and anything that conflicts with current architecture. Mark each as a question for `system-design` or `implementation-planning`, not a decision.

## Verification

Before handing back, check:

- Each goal maps to at least one acceptance criterion, and each criterion traces to a goal.
- Every criterion is observable and unambiguous; vague words have been replaced with values.
- Non-goals exist and are explicit.
- Error, permission, and empty states are covered for each main flow.
- Assumptions and open questions are listed separately and each open question has an owner or a proposed default.
- Nothing in the document dictates implementation without a cited constraint.

## Report

Return a PRD-lite in this order, scaled to the request (a small feature may fit on one screen):

1. **Problem and outcome** - one paragraph, plus success metric(s).
2. **Users and context.**
3. **Scope** - in scope, non-goals, deferred.
4. **User stories and acceptance criteria.**
5. **Non-functional requirements.**
6. **Constraints and dependencies** - with sources.
7. **Assumptions** - labeled as such.
8. **Open questions** - numbered, each with a recommended default and why it matters.
9. **Risks / feasibility flags** for engineering.

State what was derived from evidence (ticket, code, analytics) versus inferred. If you checked current behavior (ran the product, read code paths, queried analytics), say what you actually ran and found, and list what was not run or not checked; never describe current behavior as verified when it was only assumed. Suggest the next step once open questions are resolved (use `implementation-planning`).
