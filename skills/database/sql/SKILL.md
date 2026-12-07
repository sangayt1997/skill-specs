---
name: sql
description: Write, modify, debug, or review SQL for the project's actual engine and version: joins, aggregation, NULL semantics, window functions, CTEs, upserts, updates and deletes, transactions, locking, and isolation, with parameterized inputs. Use when the correctness or wording of a statement is the main task. Not for making slow queries faster or choosing indexes (use `query-performance`), schema modeling (use `database-design`), or rolling out schema changes (use `migrations`).
---

# SQL

Make data semantics evident in the statement and enforce safety at the database boundary.

## Working method

1. Identify the engine/version, schema, constraints, data shape, expected result, access path, transaction boundary, and existing style.
2. State edge semantics: duplicates, nulls, ordering, timezone, collation, concurrent changes, and empty input.
3. Write explicit set-based SQL with bind parameters and qualified columns.
4. Inspect the plan for important queries and test representative and adversarial cases.
5. For mutations, validate affected rows, atomicity, retry behavior, and recovery before execution.

## Guardrails

- MUST NOT execute `INSERT`, `UPDATE`, `DELETE`, `MERGE`, DDL, or `TRUNCATE` against any non-disposable database (shared dev, staging, production, or a replica) without explicit user authorization that names the specific database and statement. Writing the SQL is not authorization to run it.
- Before an authorized write, verify the exact connection target, run the equivalent `SELECT` to preview affected rows, and have a recovery plan (backup, point-in-time restore, or reversing statement).
- Never print, log, or commit connection strings or credentials; redact sensitive values in query results you report.
- Bind data values through the driver. Never concatenate untrusted input into SQL.
- Parameters cannot safely stand in for identifiers or keywords; map dynamic identifiers and sort choices through a strict allowlist.
- Use a least-privilege database identity and preserve tenant and authorization predicates.
- Avoid `SELECT *` in stable application contracts and joins; make schema dependencies visible.

## Relational semantics

Choose joins from required cardinality and missing-row behavior. Confirm that join keys are unique where one-to-one or many-to-one behavior is assumed. Prevent accidental many-to-many multiplication before aggregating. Use `EXISTS` for existence checks when it expresses intent better than a join, and `NOT EXISTS` for anti-joins where `NOT IN` plus `NULL` would be ambiguous.

Remember SQL uses three-valued logic. Compare nulls with dialect-supported null predicates, not ordinary equality. Define whether null sorts first or last rather than relying on a dialect default. Use `IS DISTINCT FROM` or an equivalent only after confirming support.

Aggregation changes row grain: state the output grain, group every nonaggregated dependency as required by the dialect, and distinguish `COUNT(*)` from `COUNT(nullable_column)`. Use window functions when retaining row detail; define deterministic partitioning and ordering.

Without `ORDER BY`, row order is unspecified. Pagination ordering must be total and stable, usually including a unique tie-breaker. Treat collation, case folding, and timezone conversion as business semantics.

## Data modification

Scope updates and deletes with precise predicates and verify expected cardinality. Prefer constraints and atomic conditional statements over read-then-write checks. Use upsert/merge only after understanding the engine's conflict target, trigger behavior, concurrency semantics, and returned-row behavior.

For bulk work, batch by stable keys and account for locks, log growth, replicas, cancellation, and retries. Do not assume a transaction makes an external API or message publish atomic; use an outbox or equivalent pattern where needed.

## Transactions and concurrency

Set the transaction boundary around a business invariant, not arbitrary repository calls. Know the engine's default isolation and the anomalies it permits. Use row locks, optimistic versions, unique constraints, or serializable transactions according to the conflict being prevented.

Keep transactions short, acquire locks in consistent order, and do not hold them across user interaction or slow network calls. Deadlocks and serialization failures may be expected; retry the entire transaction only when operations are idempotent and attempts are bounded.

## Maintainability and performance

Use CTEs, derived tables, or views to clarify distinct logical stages, while checking version-specific materialization behavior. Comment the reason for non-obvious constructs, not syntax. Prefer engine-supported, portable constructs when portability is required; otherwise use the chosen dialect explicitly.

Inspect plans for high-impact statements using realistic bind values and data. An index is not a substitute for correct predicates and cardinality; for tuning slow statements or choosing indexes, use `query-performance`. Measure round trips and transferred rows from the application as well as server execution.

## Verification

Run statements against a disposable database (local container, test fixture, or a throwaway copy) on the same engine and version, seeded with small hand-built fixtures whose correct answer you know:

- Include rows that exercise empty input, NULLs in join keys, filter columns, and aggregates, duplicate join keys, ties in ordering, boundary dates and time zones, and other tenants' data that must be excluded.
- Compare the result against the expected rows and row grain; check `COUNT(*)` before and after joins to catch multiplication.
- For mutations, run inside an explicit transaction: execute, inspect the affected-row count and a `SELECT` of changed and excluded rows, then `ROLLBACK`. Commit only on a disposable database or with authorization, and only when the count matches expectation.
- Run concurrent sessions for upserts and conditional updates to confirm conflict behavior and retry handling.
- Run `EXPLAIN` for high-impact statements with realistic bind values; plan modes that execute the statement (such as `EXPLAIN ANALYZE`) run writes for real, so use them on writes only inside a rolled-back transaction on a disposable database.
- Run the project's own tests that cover the query.

## Report

Report the intended result and row grain, engine/version assumptions, transaction and isolation behavior, security controls, expected cardinality, plan evidence where relevant, and any operational prerequisites. List checks actually run (with database, affected-row counts, and results) separately from checks not run or only recommended. State whether any statement was executed against a non-disposable database and on whose authorization. Never claim a statement was tested if it was not run.
