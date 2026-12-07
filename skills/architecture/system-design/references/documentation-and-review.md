# Architecture Documentation and Review Checklist

## Architecture Documentation

Keep documentation near the system and version it when practical. Prefer a small set of maintained artifacts:

- problem statement, requirements, assumptions, and non-goals;
- context plus necessary structural, dynamic, data, and deployment views;
- interface and data contracts;
- SLOs, threat model, failure analysis, and operational model;
- migration plan; and
- architecture decision records for consequential choices.

An architecture decision record should include context, decision, status, alternatives, consequences, evidence, owner, date, and review trigger. Supersede decisions rather than rewriting history without trace.

Diagrams and prose must agree with implementation. Add automated checks for stable architectural constraints, and schedule review when reality cannot be derived automatically.

## Review Checklist

Before completing the design, verify:

- stakeholders agree on outcome, scope, priorities, and non-goals;
- assumptions are visible and high-risk ones are tested;
- every component and durable fact has clear ownership;
- critical flows, trust boundaries, and failure paths are represented;
- quality attributes have measurable scenarios or SLOs;
- compatibility, migration, rollback limits, and decommissioning are defined;
- security, privacy, operations, cost, and sustainability are addressed;
- capacity and failure behavior cover the planning horizon;
- alternatives and trade-offs are honestly recorded; and
- implementation can be staged into independently verifiable increments.
