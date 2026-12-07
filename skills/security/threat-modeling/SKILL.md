---
name: threat-modeling
description: Build or review a structured threat model for a feature, service, or system design - scope, assets, actors, data-flow diagram with trust boundaries, STRIDE or LINDDUN per element, abuse cases, risk rating, mitigations with owners and tests, and residual risk. Use for design security review, "what could go wrong", RFC or architecture sign-off, new integrations, or privacy analysis. Not for writing secure code (use `secure-coding`), API controls (use `api-security`), or identity policy (use `authentication` or `authorization`).
---

# Threat Modeling

Produce a threat model that a team can act on: an explicit scope, a data-flow diagram with trust boundaries, threats enumerated per element, a prioritized risk table, and mitigations mapped to owners and verifying tests. The output is a decision record for a design, not an exploit guide or a compliance checklist.

## Working method

1. **Fix the scope.** Name the feature or system, the change being modeled (new build, modification, or existing system), what is explicitly out of scope, and the assumptions inherited from the platform (e.g. "TLS terminated at the load balancer", "cloud provider IAM is trusted").
2. **Gather evidence first.** Read the design doc, RFC, architecture diagrams, API specs, infrastructure definitions, and the code paths that implement the boundaries. Note where the documented design and the implementation disagree; that gap is often the first finding.
3. **List assets and actors.** Assets: data (by classification), credentials, money, availability, integrity of decisions, reputation. Actors: legitimate roles, anonymous users, other tenants, compromised internal services, operators and admins, third parties and their supply chain.
4. **Draw the data-flow diagram.** Elements are external entities, processes, data stores, and data flows. Mark every trust boundary where privilege, identity, network zone, tenant, or ownership changes. Prefer Mermaid or plain text so the diagram lives next to the code.
5. **Enumerate threats per element.** Apply STRIDE to each element and boundary-crossing flow. Apply LINDDUN when personal data is in scope. Write abuse cases for business logic that STRIDE does not express well.
6. **Rate each threat** for likelihood and impact using the project's existing scale if one exists; otherwise use the simple scale below and say so.
7. **Map mitigations.** For each threat above the acceptance line: existing control (with evidence), proposed control, owner, and the test or check that proves it. Hand implementation to the relevant skill.
8. **Record residual risk and triggers to re-model.** State what is accepted, by whom, and what change would invalidate the model.

## Guardrails

- **MUST** keep the output defensive: describe threats, preconditions, and impact at the level needed to choose a mitigation. **MUST NOT** produce working exploit code, payload chains, weaponized proof-of-concepts, or step-by-step attack instructions against real systems.
- **MUST NOT** scan, probe, or test live systems, third-party services, or production as part of modeling unless the user explicitly authorizes that target and scope.
- **MUST** distinguish controls verified in code or config from controls asserted in documents. Label each "verified", "documented only", or "assumed".
- **MUST** keep secrets, real credentials, and sensitive customer data out of the model; use placeholders.
- **SHOULD** model the design as built or proposed, not an idealized version. If key facts are unknown, list them as open questions instead of guessing.
- **SHOULD** stay within the agreed scope; record adjacent concerns as out-of-scope notes rather than expanding the model.
- **MAY** recommend specialist review (cryptography, payments, safety-critical, regulated data) when confidence is low.

## Data-flow diagram

A useful diagram is small enough to reason about. One diagram per feature or bounded context; decompose further only where a boundary hides complexity.

```mermaid
flowchart LR
  user([Browser user]) -->|HTTPS, session cookie| api[API service]
  subgraph tb1 [Trust boundary: internal network]
    api -->|SQL over TLS| db[(Orders DB)]
    api -->|enqueue job| q[[Job queue]]
    q --> worker[Export worker]
  end
  worker -->|signed URL upload| s3[(Object storage)]
  worker -->|webhook| partner([Partner system])
```

For each flow capture: protocol, authentication, data classification, direction, and who initiates. Flows that cross a boundary without authentication or with data reclassification deserve the most attention.

## STRIDE by element

| Element type | Usually relevant |
| --- | --- |
| External entity | Spoofing, Repudiation |
| Process | All six |
| Data store | Tampering, Information disclosure, Denial of service; Repudiation if it holds logs |
| Data flow | Tampering, Information disclosure, Denial of service |

- **Spoofing:** can a caller claim another identity, tenant, or service?
- **Tampering:** can data be altered in transit, at rest, in a queue, or through a client-controlled field?
- **Repudiation:** can an actor deny a sensitive action because it is not attributable or logs are mutable?
- **Information disclosure:** can data leak through responses, errors, logs, caches, URLs, side channels, or backups?
- **Denial of service:** can a cheap request cause expensive work, lockout, or exhaustion of a shared resource?
- **Elevation of privilege:** can a lower-trust actor reach a higher-trust operation, including via confused-deputy or admin paths?

## LINDDUN for privacy

Use when personal data, telemetry about people, or cross-context identifiers are in scope: Linking, Identifying, Non-repudiation (unwanted), Detecting, Data disclosure, Unawareness, Non-compliance. Pair each finding with a minimization, retention, consent, or access control rather than only encryption.

## Abuse cases

Write abuse cases as "As a [actor], I [misuse the feature] so that [harm]". Focus on business logic: replaying a refund, enumerating invite codes, exporting another tenant's report, chaining a low-privilege feature with a webhook to reach internal hosts. Each abuse case should name the invariant that must hold.

## Rating and prioritization

If the project has no scale, use likelihood (Low/Medium/High: exposure, attacker skill, preconditions) times impact (Low/Medium/High: data sensitivity, blast radius, reversibility). State the rationale in one line per threat. Do not present a numeric score with false precision. Treat any High-impact threat reachable by an unauthenticated or cross-tenant actor as priority regardless of perceived likelihood.

## Mitigations and ownership

For each prioritized threat record:

| ID | Threat | Element | Rating | Existing control (status) | Proposed mitigation | Owner | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T3 | Worker fetches attacker-supplied webhook URL to internal host | Export worker -> Partner | High | None (verified) | Destination allowlist, block private ranges, egress proxy | Platform team | Integration test with internal-IP URL rejected |

Prefer mitigations in order: remove the feature or data, reduce privilege or exposure, enforce at the boundary, detect and respond. Point implementation detail to `secure-coding`, `api-security`, `authentication`, `authorization`, `dependency-security`, or `infrastructure-as-code` as appropriate.

## Design review mode

When asked to review a design rather than build a full model: produce the DFD and boundary list, then report only the threats that change the design (missing boundary, wrong trust assumption, unauthenticated flow, sensitive data where it need not be, missing audit trail, single control protecting a critical asset). Order findings by severity and give each a concrete design change. State what was not examined.

## Common failure modes

- Listing generic threats ("SQL injection", "XSS") with no link to an element or flow in this design.
- Modeling only the happy path and ignoring admin, support, batch, migration, and backup paths.
- Treating the internal network, queue, or service mesh as trusted without evidence.
- Mitigations without owners or tests, so the model never changes the system.
- A model written once and never revisited after the architecture changes.

## When to re-model

Re-model when: a new trust boundary, external integration, or data class is added; authentication or tenancy changes; a component moves between networks or providers; an incident or pen-test finding contradicts an assumption; or a significant period has passed since the last review.

## Verification

- Every boundary-crossing flow in the diagram has at least one threat considered or an explicit "no material threat" note.
- Every High rating has a mitigation, an owner, and a verifying check, or a named risk acceptance.
- Claimed existing controls are traced to code, config, or test where possible; untraced claims are labeled.
- Open questions are listed, not silently assumed away.
- Where a mitigation's verifying test exists, run it or cite its latest result; where code was not read, say so.

## Report

Return: scope and assumptions; the DFD; assets and actors; the threat table with ratings and rationale; mitigations with owners and verification; residual risk and who accepts it; open questions; re-model triggers; and which controls were verified versus documented or assumed. Separate checks actually performed (code read, config inspected, tests run, with results) from checks not run or only recommended; never claim a control was verified when it was only documented.
