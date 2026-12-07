---
name: observability
description: Design, implement, or review production telemetry: SLIs and SLOs, metrics, structured logs, distributed traces (OpenTelemetry), profiles, dashboards, alerting and paging, cardinality, and sampling. Use when adding instrumentation, fixing noisy or missing alerts, or making failures diagnosable; minimize sensitive data. Not for leading a live incident (use `incident-response`), diagnosing a specific bug (use `debugging`), or capacity planning (use `scalability`).
---

# Observability

Make important user outcomes measurable and failures diagnosable without requiring a redeploy. For an active outage, use `incident-response`; for diagnosing one specific bug, use `debugging`.

## Working method

1. Identify users, critical journeys, service boundaries, failure modes, and operational decisions.
2. Define service-level indicators from user-visible success, latency, freshness, correctness, or durability; set objectives only with product and operational agreement.
3. Inventory existing signal schemas, collectors, dashboards, retention, cost, and incident gaps.
4. Instrument boundary operations consistently and correlate signals through context propagation.
5. Build actionable alerts and diagnostic views, then test them during failures.
6. Measure overhead, volume, cardinality, and sensitive-data exposure.

## Guardrails

- Never record secrets, credentials, session tokens, raw authorization headers, or unnecessary personal data.
- Do not place unbounded values such as user IDs, request IDs, raw URLs, or error messages in metric labels.
- Do not use logs as a substitute for metrics at high-volume aggregate questions.
- Telemetry must not break the user operation when its backend is unavailable; use bounded buffering and failure isolation.
- MUST NOT change production alert routing, silence or delete alerts, or alter shared collector/agent configuration without explicit authorization for that target; a broken pipeline or muted page hides real incidents.
- Sampling must preserve errors and important rare paths according to policy; sampled traces cannot prove exact totals.

## Signals

**Metrics** answer aggregate rate, error, duration, and saturation questions. Use counters for monotonic events, gauges for current state, and histograms for distributions. Choose buckets/views appropriate to objectives and control attributes deliberately.

**Logs** describe discrete events. Emit structured fields with stable event names, severity, service/version/environment, correlation IDs, outcome, and safe diagnostic context. Log exceptions once at the boundary that can act on them; avoid duplicate stack traces through every layer.

**Traces** show causal request paths. Create spans at meaningful service, queue, database, and external boundaries; propagate context across async work; record outcome and bounded semantic attributes. Avoid a span per trivial function.

**Profiles** locate resource-consuming code when runtime and maturity allow. Treat profiling data as potentially sensitive and manage overhead and retention.

## SLOs, dashboards, and alerts

Measure SLIs at the closest reliable point to user experience. Define good and total events precisely, including exclusions. Use error budgets to inform reliability decisions, not to hide individual customer impact.

Dashboards should move from service outcome to dependency and resource cause. Show rate, errors, latency distributions, saturation, deployments, and comparisons to normal baselines. Preserve units and avoid misleading averages.

Alert on symptoms that require timely action. Every page needs an owner, severity, actionable description, linked runbook, and deduplication/grouping. Use multi-window burn-rate or similarly robust detection where SLOs exist. Route non-urgent conditions to tickets or dashboards.

## Correlation, cost, and resilience

Use consistent semantic conventions and resource identity. Correlate logs with trace/span IDs and deployment version. Baggage crosses trust boundaries: allowlist it, limit size, and never propagate secrets.

Set retention, sampling, aggregation, and attribute policies by investigative value and cost. Test collector backpressure, exporter failure, queue saturation, and application overhead. Ensure clocks are synchronized enough for cross-system diagnosis.

## Verification

Run what the environment allows; record each command and its result.

- **Signal emission**: exercise success, client error, server error, timeout, cancellation, retry, and dependency failure (tests or a local run with a console/in-memory exporter) and confirm each emits the expected metric increments, log events, and span status.
- **Propagation**: confirm one request produces a single trace across process, queue, and async boundaries (same trace ID in each service's spans and logs).
- **Sensitive data**: grep emitted logs, span attributes, and metric labels from the test run for tokens, authorization headers, passwords, emails, and other personal fields; confirm redaction works.
- **Cardinality**: list label/attribute value sets for new metrics and confirm each is bounded; estimate series count.
- **Alerts**: validate rule syntax with the backend's tool (for example `promtool check rules` and `promtool test rules`), and confirm the alert fires and resolves on synthetic data or a controlled failure; check each page links a runbook.
- **Resilience**: stop the collector/exporter and confirm the application keeps serving with bounded memory; measure overhead on a representative workload where feasible.

## Report

Hand back user outcomes and SLIs, signal schema, context propagation, dashboards/alerts/runbooks, privacy and cardinality controls, sampling/retention, failure behavior, estimated overhead, and known blind spots. List checks run with their results separately from checks not run or only recommended (for example alert firing that needs production traffic). Never claim an alert or dashboard works unless it was observed doing so.
