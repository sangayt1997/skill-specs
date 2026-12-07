---
name: incident-response
description: Handle production incidents and their aftermath - declare and set severity, mitigate before root cause via rollback, feature flag, scaling, or failover, run communication cadence, capture a timeline, investigate read-only first, control changes during the incident, write runbooks, and lead blameless post-incident reviews tied to SLOs. Use for outages, "prod is down", pages, degraded service, on-call, or postmortems. Not for code-level root cause (use `debugging`), telemetry design (use `observability`), or rollout mechanics (use `deployment`).
---

# Incident Response

Restore service first, keep stakeholders accurately informed, and leave behind a timeline and review that make recurrence less likely. During an active incident the agent acts as an investigator and scribe that proposes actions; the incident owner decides and authorizes any change to production.

## Working method

1. **Establish the incident frame.** Who is the incident owner (incident commander)? What is the user-visible symptom, when did it start, which services/regions/tenants are affected, and what changed recently (deploys, config, flags, infrastructure, dependencies, traffic)?
2. **Classify severity** using the organization's scale if one exists (find it in runbooks or on-call docs); otherwise use the default below and say so.
3. **Investigate read-only.** Dashboards, logs, traces, error trackers, deploy history, status pages of dependencies, recent merged changes. Form hypotheses ranked by likelihood and cost to test.
4. **Propose mitigation before root cause.** Pick the fastest reversible action that reduces user impact: roll back the last change, disable a feature flag, shed or rate-limit load, scale out, fail over, drain a bad node or region. State expected effect, risk, and how to confirm it worked.
5. **Execute only with authorization**, one change at a time, recording each in the timeline, then verify with the same signal that showed the impact.
6. **Communicate on a cadence** until resolved (see Communication).
7. **Resolve and hand off.** Confirm recovery against SLIs over a stable window, note any temporary mitigations that must be reverted or made permanent, and open the post-incident review.

## Guardrails

- **MUST NOT** mutate production - deploy, roll back, toggle flags, scale, restart, fail over, run write queries, delete data, change DNS or firewall rules, rotate credentials - without explicit authorization from the incident owner for that specific action.
- **MUST** prefer read-only commands and least-privilege access during investigation. If a diagnostic command has side effects (heap dumps that pause a process, cache flushes, restarts), treat it as a change.
- **MUST** record every action, who authorized it, and its observed effect with UTC timestamps.
- **MUST NOT** paste secrets, tokens, or customer personal data into incident channels, timelines, or reports; redact identifiers to the minimum needed.
- **MUST NOT** state a root cause or "resolved" without evidence from telemetry; label hypotheses as hypotheses.
- **SHOULD** change one variable at a time so the effect of each mitigation is attributable.
- **SHOULD** freeze unrelated deploys and changes to affected systems for the incident's duration unless the owner decides otherwise.
- **MAY** suggest escalating severity or paging additional owners when impact grows or the current responders lack access or expertise.

## Severity

Default scale when none exists:

| Sev | Meaning | Typical response |
| --- | --- | --- |
| 1 | Critical user-facing outage, data loss or security breach in progress, or broad SLO breach | Immediate all-hands, exec and customer comms, updates every 15-30 min |
| 2 | Major degradation of a key journey or a significant customer segment | Dedicated responders, stakeholder updates every 30-60 min |
| 3 | Minor or contained impact, workaround exists | Owning team handles in hours, internal note |
| 4 | No current user impact, risk of escalation | Ticket, fix in normal flow |

Declare early and downgrade later; under-declaring delays help. Suspected security incidents follow the organization's security response process, which may restrict who is informed and how evidence is preserved.

## Mitigation choices

- **Rollback** is preferred when a recent change correlates with onset and the previous version is compatible with current data and schema. If a migration or event format change makes rollback unsafe, use a flag or roll forward instead (see `deployment`).
- **Feature flag / kill switch** when the faulty path is isolated behind one.
- **Load shedding or rate limiting** when a traffic spike or retry storm is saturating a dependency; protect the critical path over secondary features.
- **Scale out** only when saturation is the cause, not a symptom of a slow dependency or a leak; scaling into a failing database makes it worse.
- **Failover** to another region/replica when the fault is localized and the target has been tested; account for data replication lag.
- **Bypass a dependency** with cached or degraded responses when the business accepts reduced functionality.

## Communication

- Assign roles explicitly when more than one person responds: incident owner, operations lead, communications lead, scribe.
- Each update states: current impact, what is being tried, what is known vs suspected, next update time. No speculation about cause in external updates.
- Keep one source of truth (incident channel or document) and link it everywhere.
- Announce resolution with the recovery time, residual risk, and when the review will happen.

## Timeline capture

Record in UTC: first detection (alert or report) and how, declaration, each hypothesis tested, each action and authorizer, each observable change in impact, mitigation, and resolution. Derive time to detect, time to mitigate, and time to resolve from it. Preserve links to dashboards and log queries, since retention may expire.

## Runbooks

A good runbook entry: symptom and alert that triggers it, quick checks (read-only), decision points, the mitigation commands with required permissions and expected effect, how to verify, and how to undo. Write runbooks for repeated or high-severity failure modes; update them as an action item after each incident where they were missing or wrong.

## Post-incident review

- **Blameless:** describe what people knew and why their actions made sense at the time. Focus on system conditions, not individuals.
- **Contributing factors, not a single root cause:** triggering change, latent conditions, detection gaps, missing safeguards, slow or confusing mitigation, communication gaps.
- **Impact:** users, duration, data, SLO and error-budget consumption, contractual or regulatory implications.
- **Action items:** specific, owned, prioritized, and dated, split into prevent, detect, mitigate, and process. Prefer automated safeguards over "be more careful". Track them to completion.
- **Linkage to SLOs:** if the error budget is exhausted, apply the agreed policy (for example, prioritize reliability work or slow releases).

Use `debugging` for the code-level root cause analysis and `observability` for fixing detection or alerting gaps identified in the review.

## Common failure modes

- Chasing root cause while users remain impacted and a rollback was available.
- Several responders making simultaneous changes, making it impossible to tell what helped.
- Declaring resolution on a single good data point while the backlog or retry wave is still draining.
- Postmortems whose only action item is "add more tests" with no owner or date.
- Temporary mitigations (scaled-up capacity, disabled features, manual config) never reverted or codified.

## Verification

- Recovery confirmed on the user-facing SLI that showed the impact, over a defined stable window.
- Every production action in the timeline has an authorizer and an observed effect.
- Temporary mitigations listed with owners for reversal or codification.
- Review action items each have an owner and a due date.

## Report

During an incident return: current status and severity, impact, hypotheses ranked with evidence, recommended next action with risk and verification signal (awaiting authorization), and actions taken so far. After resolution return: timeline, impact and SLO consumption, contributing factors, mitigations still in place, action items with owners. In both phases, separate checks actually run (with the observed result) from checks not run or only recommended, and never claim a mitigation worked or service recovered without the telemetry that shows it.
