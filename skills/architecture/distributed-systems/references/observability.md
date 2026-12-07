# Distributed Observability and Operations

Provide a correlation model spanning requests, messages, retries, workflow steps, and durable state transitions. Use stable identifiers with bounded telemetry cardinality.

Measure user outcomes and distributed mechanics:

- availability, latency distributions, throughput, and correctness indicators;
- dependency errors, deadlines, cancellations, retries, and retry amplification;
- replica lag, quorum health, leader or membership changes, and repair backlog;
- queue age, consumer lag, duplicate rate, dead letters, and replay progress;
- partition load, skew, rebalancing, and hottest keys; and
- workflow age, stuck states, compensation, and reconciliation backlog.

Logs must distinguish expected rejections from system failures and avoid secrets or sensitive payloads. Traces are sampled evidence, not a correctness mechanism. Provide operational controls to pause consumers, drain traffic, quarantine messages, limit retries, and reconcile state safely.
