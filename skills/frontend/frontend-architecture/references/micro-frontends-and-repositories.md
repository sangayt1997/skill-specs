# Micro-Frontends and Repository Strategy

## Micro-Frontend Decision

Consider independently delivered frontend units only when several of these are real requirements:

- autonomous teams own distinct business capabilities end to end;
- independent release and rollback materially reduce coordination or risk;
- incremental replacement cannot be achieved with modules in one deployment;
- runtime isolation or different technology lifecycles are necessary; and
- a stable shell and integration contract can preserve one product experience.

Account for duplicate dependencies, larger payloads, version skew, routing, authentication, shared state, styling isolation, accessibility consistency, observability, local development, end-to-end testing, incident ownership, and atomic cross-boundary changes.

Prefer build-time packages or a modular monolith when independent runtime deployment is not needed. If using micro-frontends, minimize communication, align boundaries with user-visible capabilities, publish compatibility contracts, and keep shared runtime dependencies deliberately governed.

## Repository and Package Strategy

Choose a monorepo or multiple repositories from ownership and delivery needs, not frontend fashion.

A monorepo can support atomic changes, shared tooling, dependency visibility, and coordinated refactoring, but needs boundary enforcement and scalable CI. Multiple repositories can strengthen autonomy and permissions, but increase versioning, discovery, duplicated automation, and cross-repository change cost.

For internal packages:

- publish only when independent consumption or release is required;
- define ownership and support policy;
- use semantic compatibility appropriate to consumers;
- test package exports and built artifacts, not only source aliases;
- avoid multiple incompatible copies of singleton runtimes; and
- automate dependency and API-boundary checks.
