# Operability and Observability

Design how the system will be understood and controlled in production.

Define:

- service and dependency health;
- SLI measurements and alert conditions;
- structured logs, metrics, traces, and correlation identifiers;
- dashboards by user journey, component, tenant, and failure domain as appropriate;
- safe configuration, feature flags, and runtime limits;
- runbooks for common failures and recovery;
- ownership, escalation, and support boundaries;
- audit and diagnostic access controls; and
- capacity, cost, security, and dependency review cadence.

Prefer alerts on actionable user impact or imminent exhaustion over raw resource noise. Ensure telemetry remains useful during overload and does not expose secrets, create unbounded cardinality, or become a failure amplifier.
