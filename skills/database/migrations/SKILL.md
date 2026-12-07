---
name: migrations
description: Plan, write, validate, or review production schema and data migrations with mixed-version compatibility (expand, migrate, contract), bounded locking, resumable backfills, verification, and recovery. Use for zero-downtime renames, adding NOT NULL or constraints to large tables, backfills, dropping columns, or reviewing migration files under rolling deploys; never execute against production without explicit authorization. Not for initial schema modeling (use `database-design`), application rollout (use `deployment`), or provisioning databases (use `infrastructure-as-code`).
---

# Migrations

Evolve persisted data without relying on an instant, perfectly ordered deployment.

## Working method

1. Inventory engine/version, data size and skew, traffic, replicas, migration framework, deployed application versions, and recovery objectives.
2. Classify the change by compatibility, locking, rewrite, validation, backfill, and irreversibility risk.
3. Consult authoritative engine documentation and test the generated SQL—not only ORM declarations.
4. Design an expand–migrate–contract sequence that tolerates rolling deploys and rollback.
5. Rehearse on production-shaped data, observe locks and duration, and define stop criteria.
6. Execute only in the environment explicitly authorized; verify every phase before contraction.

## Guardrails

- MUST NOT run a migration, backfill, or ad hoc DDL/DML against any non-disposable database (shared dev, staging, production, or a replica) without explicit user authorization that names the specific environment and database. Authorization for one environment or phase does not extend to others; confirm the connection target immediately before executing.
- Never print, log, or commit database credentials or connection strings; reference them through the project's secret mechanism.
- Never assume a DDL statement is metadata-only, transactional, online, or reversible across engines or versions.
- Do not combine a large backfill and blocking schema change in one opaque transaction.
- Do not drop or narrow data while any live code, rollback target, report, replica, or integration still needs it.
- A down migration is not recovery when it would discard transformed data. Prefer forward repair or restore/replay planning.
- Use bounded batches, checkpoints, idempotency, and throttling for data movement.

## Expand–migrate–contract

**Expand:** add compatible structures and indexes, usually nullable or with semantics that do not require an immediate table-wide rewrite. Deploy code that can tolerate old and new forms. If dual writing, define source of truth, atomicity, retries, and reconciliation.

**Migrate:** backfill in bounded deterministic batches. Use stable keys, checkpoint progress, handle concurrent changes, and make reruns safe. Measure replication lag, lock waits, database load, error rate, and application latency. Validate counts, constraints, samples, checksums, or domain invariants.

**Contract:** switch reads to the new representation, stop old writes, observe through the rollback window, validate again, then remove old structures in a separate deliberate release.

Avoid indefinite dual writes: they create two sources of truth and complicated failure modes. Prefer transactional writes where possible, or use an outbox/change stream plus reconciliation when boundaries differ.

## Analyze operational risk

For each statement determine lock mode and duration, table rewrite or scan, transaction-log growth, temporary and final disk use, replica behavior, connection impact, and cancellation semantics. Set lock/statement timeouts where supported and define abort thresholds before starting.

Adding a constraint may be separated into creation and later validation on engines that support it. Adding an index may have an online/concurrent form with special restrictions and cleanup needs. Adding a non-null/default column varies significantly by engine version; verify actual behavior.

## Data backfills

- Select batches by stable indexed ranges rather than offset pagination.
- Commit batches independently and persist progress outside process memory.
- Make the transformation deterministic and safe to retry.
- Prevent an old batch from overwriting newer user changes with version checks or conditional updates.
- Throttle by measured system health, not a fixed delay alone.
- Quarantine and report malformed rows; do not silently coerce important data.
- Run reconciliation until no drift remains before cutover.

## Rollout and recovery

Specify prerequisites, exact ordering, owner, maintenance constraints, observability, pause/resume, rollback point, and post-deploy validation. Backups help only if recoverability and restore time are tested; identify point-in-time recovery and replay consequences. Coordinate application rollout sequencing separately (use `deployment`).

## Verification

Run these against a disposable database on the same engine and version, seeded with production-shaped volume where locking or duration matters:

- Render the actual SQL the framework will execute (dry-run or SQL-print mode) and review it statement by statement.
- Apply on a fresh database and as an upgrade from every supported predecessor schema; diff the resulting schema against the expected one.
- Kill the migration mid-run, then rerun it; confirm it resumes or no-ops without duplicated or lost rows.
- Run the old and new application versions' test suites against the expanded schema to prove mixed-version compatibility.
- Observe lock waits and statement duration while concurrent traffic runs (for example, via the engine's lock and activity views); confirm timeouts abort cleanly.
- After a backfill, compare row counts, NULL counts, checksums, or invariant queries between old and new representations until drift is zero.
- Confirm migration metadata records success only after work is actually complete.

## Report

Report the phase plan, compatibility matrix, generated SQL, lock/rewrite analysis, data and time estimates, backfill controls, validation evidence, stop conditions, recovery path, and irreversible decisions. State which environments the migration was actually executed in and on whose authorization. Separate checks actually run (with results) from checks not run or only recommended; never claim a rehearsal, lock analysis, or reconciliation that was not performed.
