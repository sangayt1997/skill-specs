---
name: query-performance
description: Diagnose and improve database query performance and index design using workload evidence, EXPLAIN plans, cardinality, selectivity, I/O, round trips, contention, and write cost. Use for slow or expensive queries, N+1 access, and adding, removing, or reviewing indexes; preserve semantics and verify under representative load. Not for initial schema modeling (use `database-design`), rollout mechanics (use `migrations`), or application caches (use `caching`).
---

# Query Performance

Improve the user-visible workload, not an isolated query benchmark. Create the smallest evidence-backed change—query, access pattern, statistics, or index—that serves important workloads without unacceptable write, storage, or maintenance cost.

## Diagnose before changing

1. Define the affected operation and latency/error objective.
2. Capture normalized statements, frequency, p50/p95/p99 duration, rows examined/returned, I/O, CPU, waits, locks, concurrency, and representative bind-value distributions.
3. Trace application work to reveal N+1 access, repeated queries, connection waits, serialization, and network transfer.
4. Identify engine and version; inspect schema, statistics, table size, existing indexes, constraints, write rate, and the actual execution plan in a safe representative environment.
5. Explain why the current access path is costly, form a falsifiable bottleneck hypothesis, and change one material factor at a time.
6. Compare before/after behavior under production-shaped load and concurrency; define rollback and a post-release observation window.

## Guardrails

- Preserve result semantics, ordering, isolation, authorization, and tenant filters.
- MUST NOT run plan modes that execute statements (for example `EXPLAIN ANALYZE` on writes) against valuable data merely to inspect them.
- MUST obtain explicit user authorization naming the target database before creating or dropping indexes, changing statistics or configuration, or running load tests against any non-disposable environment.
- Never print or commit credentials, and avoid copying real customer values from slow-query logs into reports; redact bind values.
- Do not optimize from a single literal, a cold development database, or planner cost alone; development-scale plans rarely represent production cardinality or skew.
- Do not force an index or disable planner strategies until statistics, estimates, and alternatives are understood.
- Do not hide a systemic problem behind aggressive caching without freshness and invalidation semantics.
- Parameterize untrusted values; optimization never justifies SQL injection risk.

## Application access patterns

Eliminate N+1 queries through set-oriented retrieval, safe eager loading, batching, or data loaders while controlling row multiplication. Select only needed columns and rows. Paginate large results with stable deterministic ordering; prefer keyset/seek pagination for deep, frequently traversed datasets when its navigation trade-offs fit.

Reduce round trips, but do not create one enormous join that multiplies entities, spills memory, and transfers duplicates. Compare joined retrieval, multiple bounded queries, aggregation, and precomputation against actual data shape. Stream large results only when connection occupancy, cancellation, and backpressure are handled.

## Read execution plans

Read estimates and actuals separately: access method, join order and algorithm, scanned and returned rows, filter losses, loops, sorts/spills, heap/table lookups, buffers/I/O, memory, and timing. Investigate:

- estimate-to-actual cardinality errors and skew (usually a statistics or model problem before an index problem);
- full scans that examine far more rows than returned;
- inefficient join order or algorithm, and repeated inner operations;
- sorts, hashes, or aggregations spilling to disk;
- random lookups and excessive heap/table fetches;
- filters applied after large intermediate results;
- lock, I/O, CPU, memory, or connection-pool waits.

Sequential scans are not inherently wrong, and index scans are not inherently fast. Judge by table size, selectivity, cache state, and total cost. Refresh or improve statistics only with an understanding of sampling, correlation, and operational overhead.

## Index decisions

Map equality predicates, ranges, joins, ordering, grouping, and selected columns to the engine's index rules. For B-tree-style composite indexes, leading columns and the transition from equality to range commonly determine efficient navigation; verify rather than applying folklore. Consider how sort direction, null ordering, collation, expressions, and operator classes affect eligibility.

Use purpose-built index types where appropriate:

- unique indexes or constraints for uniqueness;
- partial or filtered indexes for stable selective predicates;
- expression/function indexes for matching normalized expressions;
- covering/include columns when the engine can perform index-only access;
- full-text, spatial, inverted, or block-range indexes for their supported operators and distributions.

The predicate must match what the optimizer can prove. Parameterization, implicit casts, functions on indexed columns, collation differences, and type mismatches can make a plausible index unusable.

Estimate selectivity from realistic value distribution, not distinct-count averages. Account for skew, correlated columns, hot tenants, and stale statistics. A low-selectivity index may still help a covering query, ordered limit, or selective partial predicate; a high-selectivity index may still lose when the query returns much of the table.

Every index consumes storage and cache, increases insert/update/delete work, can amplify WAL or replication traffic, and needs maintenance. Wide keys and included columns magnify these costs. Remove an index as redundant only after proving no constraint, query, or operational tool depends on it—an index supporting a constraint is not redundant merely because another index shares a prefix.

Verify online/concurrent build syntax, transaction restrictions, lock behavior, disk headroom, and failure cleanup for the exact engine version; ship index changes through the migrations workflow.

## Other corrective options

Choose among query reformulation, better predicates/types, eliminating implicit casts, batching, schema correction, materialized summaries, partition pruning, or workload scheduling. Avoid hints unless there is strong evidence and a plan for data evolution.

Keep transactions short but semantically complete. Diagnose lock contention and hot rows before tuning SQL text. When replicas serve reads, define acceptable lag and read-after-write behavior.

## Verification and regression control

Capture plans with the engine's plan tooling (for example `EXPLAIN (ANALYZE, BUFFERS)` in PostgreSQL or `EXPLAIN ANALYZE` in MySQL 8; check the installed version's docs) for read queries, or inside a rolled-back transaction on a disposable copy for writes. Confirm the rewritten query returns the identical result set (row counts and checksums) as the original across representative parameters. Use representative cardinality, skew, concurrency, warm and cold cache where relevant, and parameter distributions. Measure end-to-end latency plus database time, rows examined, logical/physical I/O, CPU, memory/spills, locks, connections, index size, and write throughput. Check plan stability across common and worst-case parameters, and confirm a new index does not regress more important queries.

Add a regression benchmark or query budget only when stable enough to be useful.

## Report

State the evidence and root cause, semantic constraints, chosen change (including any index definition and the queries it supports), predicted and measured before/after results, plan differences, write/storage/build cost, engine/version assumptions, rollout and rollback method, monitoring window, and remaining risk. State plainly when no new index or change is the best result. Separate measurements and checks actually run (with numbers and environment) from those not run or only predicted; never present an estimated improvement as measured.
