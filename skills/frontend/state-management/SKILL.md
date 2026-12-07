---
name: state-management
description: Choose, model, implement, or review frontend state ownership across component state, URL, server cache (TanStack Query, SWR), shared client stores (Redux, Zustand, context), forms, and browser persistence. Use when state is duplicated, out of sync, shared across features, persisted, or a store is being added or replaced; preserve the existing solution unless evidence justifies change. Not for server-side caches (use `caching`) or bugs inside a single component's hooks (use `react`).
---

# State Management

Give each piece of state one clear authority, a lifecycle matching the user experience, and an update path that preserves invariants. Use the smallest state mechanism that meets sharing, persistence, synchronization, performance, and debugging needs.

State management is primarily an ownership and lifecycle problem. A global store does not resolve ambiguous authority, redundant values, server freshness, or URL semantics; it can merely centralize them.

## Working Method

1. Inventory the state involved and classify each value by authority, consumers, lifetime, and write path.
2. Remove values derivable from existing state or props.
3. Put state in the narrowest owner capable of coordinating all legitimate consumers.
4. Choose the mechanism by state category rather than using one store for everything.
5. Define initialization, transitions, validation, concurrency, errors, reset, persistence, and migration.
6. Expose narrow selectors and intent-oriented operations.
7. Test transitions, rerenders, navigation, reload, multiple tabs, stale data, failures, and cleanup as applicable.
8. Measure before introducing selector memoization, fine-grained subscriptions, normalization, or a new library.

Do not replace an established store or data-fetching solution to implement one feature unless the user requests it or the current tool cannot meet a demonstrated requirement. For bugs inside one component's hooks (use `react`); for server-side caches (use `caching`); for typing state models and discriminated unions (use `typescript`); for Next.js server caching and revalidation (use `nextjs`).

## Guardrails

- **MUST** identify one authoritative owner for every independent fact.
- **MUST** keep state transitions valid, immutable where required by the tool, and observable through supported APIs.
- **MUST** distinguish server data, client interaction state, URL state, form drafts, and persisted preferences.
- **MUST** define freshness, invalidation, identity, and error behavior for cached server data.
- **MUST** validate and version untrusted or persisted state before use.
- **MUST NOT** store secrets, trusted authorization decisions, or sensitive tokens in ordinary frontend state or web storage.
- **MUST NOT** mirror the same writable fact in multiple stores without an explicit authority and synchronization protocol.
- **MUST NOT** put derived values in state merely to avoid recalculation.
- **MUST NOT** make every local UI flag global for consistency.
- **MUST NOT** log, persist, or send state containing personal data or credentials to devtools, analytics, or third-party services without redaction and authorization.
- **MUST NOT** claim tests, measurements, or multi-tab/SSR checks that were not run.
- **SHOULD** express domain changes as intent rather than exposing arbitrary setters.

## Classify State Before Choosing a Tool

Use these categories:

| Category | Typical authority and mechanism | Key concern |
| --- | --- | --- |
| Local UI | Owning component or local reducer | Component lifetime and reset |
| Shared client workflow | Nearest common owner, context/reducer, or existing store | Coordinated transitions |
| Server resource | Server plus framework/query cache | Freshness, invalidation, races |
| URL/navigation | Router and URL | Shareability, history, parsing |
| Form draft | Form/component owner or form library | Validation, dirty state, submission |
| Persistent preference | Server profile or versioned browser storage | Privacy, migration, cross-device behavior |
| External browser state | Purpose-built subscription | Consistent snapshots and cleanup |
| Derived state | Computation or selector | Avoid synchronization |

One feature can use several categories. A search page may keep the query and filters in the URL, results in a server-data cache, open-row state locally, and column preferences in versioned storage.

## Model State and Transitions

Describe state in terms of meaningful modes and events. Avoid independent booleans that permit impossible combinations such as `isLoading && isSuccess && hasError`.

Use a discriminated model when states have different valid data:

```text
idle
pending(previousData?)
success(data)
empty
failure(error, previousData?)
```

Define:

- initial state and source;
- valid events and transitions;
- invariants protected by each transition;
- pending and cancellation behavior;
- expected versus unexpected errors;
- reset and identity change;
- optimistic state and rollback; and
- persistence or synchronization side effects.

Reducers are useful when several fields change together or transitions need one testable policy. Keep reducers pure and perform effects in the surrounding execution mechanism.

## Keep State Minimal

Do not store a value if it can be calculated from current authoritative inputs during render or through a selector. Common redundant state includes filtered lists, totals, full names, validity, selected objects duplicating selected IDs, and flags derivable from request status.

Benefits of derivation:

- no synchronization Effect;
- no stale intermediate render;
- fewer transitions and impossible states;
- easier serialization and debugging; and
- one place to change the rule.

Memoize only expensive or referentially significant selectors after measuring. Memoization is not authority and its cache may be discarded.

## Local State

Keep transient interaction state local when no distant consumer needs it: disclosure, hover, current tab within a component, draft input, pending affordance, measured layout, or widget-specific selection.

- Initialize from props only when the prop is an initial value and future changes intentionally do not control state.
- If the parent must control the value, accept it as controlled state and emit intent changes.
- Reset using component identity, an explicit event, or navigation lifecycle—not an Effect copying new props.
- Lift only as high as the nearest owner coordinating the consumers.

Locality limits rerenders, reduces coupling, and makes deletion easier. It is not less architectural than a store.

## Shared Client State

Use shared client state for information created and owned by the current application session that several distant components must coordinate: a multi-step workflow, unsaved workspace, local selection spanning panes, or client-only domain simulation.

Start with lifted state and props. Use context with a reducer for a complex subtree when update frequency and consumer reach are manageable. Use the project's external store when state crosses many independent trees, needs selector subscriptions, middleware, devtools, undo, offline operations, or non-React consumers.

For store design:

- organize by domain ownership rather than screen or action type;
- expose commands/events and selectors, not a raw mutable singleton;
- keep update logic near owned state;
- normalize relational collections when updates and lookup benefit;
- subscribe to the smallest stable slice needed;
- keep initialization deterministic; and
- define store lifetime per application, request, route, workspace, or test.

Do not create one process-global server-rendering store shared across requests. Isolate request and user state.

## Server State and Query Caches

Server data remains authoritative on the server. A client query cache is a time-bounded replica with asynchronous lifecycle, not ordinary application state.

For every query define:

- stable key containing all inputs that change the result, including tenant or scope where relevant;
- fetch function, authentication context, and cancellation behavior;
- fresh/stale policy and garbage-collection lifetime;
- retry conditions and limits;
- initial, placeholder, and previous-data semantics;
- invalidation or direct update after mutations;
- pagination/infinite-query identity; and
- error, offline, focus, and reconnect behavior.

Inspect the installed library version and defaults. Query libraries may consider data stale immediately, refetch on mount/focus/reconnect, retry failures, structurally share results, and collect inactive entries after a default interval. Configure from product semantics, not surprise avoidance.

Do not copy query results into a global client store merely so distant components can read them; subscribe to the cache through its supported API. Keep client-only edits separate until committed or model an explicit optimistic overlay.

## Query Keys and Invalidation

Query keys are cache identity contracts.

- Include every parameter affecting authorization, locale, filters, sort, pagination, representation, or result.
- Use a consistent hierarchical factory or convention.
- Avoid object identity or unstable serialization when the library does not normalize it.
- Never omit tenant/user scope from shared caches.
- Invalidate the narrowest domain set that became stale.
- Await invalidation when the workflow must remain pending until fresh data is visible.

Prefer invalidation and authoritative refetch when recomputing all affected cached views is complex. Use direct cache updates when the mutation response contains authoritative data and all impacted keys are known.

Test two users or tenants, parameter changes, inactive queries, navigation away/back, and concurrent mutations to detect cache contamination and stale views.

## Mutations and Optimistic State

Use optimistic UI only when success is likely, the action is reversible or reconcilable, and temporary divergence will not mislead users about a critical outcome.

Define:

- client correlation or idempotency identity;
- which in-flight queries must be canceled or protected;
- optimistic overlay or cache update;
- snapshot/rollback or authoritative refetch;
- concurrent optimistic mutation ordering;
- server conflict and validation response;
- final invalidation/reconciliation; and
- user messaging while pending and after failure.

For financial, destructive, permission, inventory, or externally visible actions, prefer truthful pending UI over false success unless the domain explicitly supports optimistic semantics.

Do not let a late response overwrite newer state. Associate results with request identity, version, or latest accepted transition.

## URL State

Put state in the URL when it should survive refresh, participate in back/forward navigation, be shareable/bookmarkable, or identify a server-renderable resource or view.

Common URL state includes search terms, filters, sorting, pagination, selected resource, tab representing a meaningful subview, and modal routes that users can deep-link.

- Parse and validate all URL input; it is untrusted.
- Define defaults and canonical serialization.
- Keep ordering deterministic and omit redundant default parameters when useful.
- Use push for meaningful navigable changes and replace for transient corrections or high-frequency edits.
- Debounce only URL writes where history and responsiveness semantics remain correct.
- Preserve unrelated parameters owned by other features.
- Handle browser back/forward as an authoritative state change.

Do not duplicate URL state in a writable store. Derive from the router and write through navigation. Temporary input may remain local until the user commits it to the URL.

## Form State

Keep ordinary form drafts local to the form or established form library. Form state includes raw values, touched/dirty metadata, client errors, submission status, and possibly a baseline for reset.

- Preserve raw user input even when it is temporarily invalid.
- Normalize at a deliberate boundary rather than on every keystroke when normalization disrupts editing.
- Validate authoritatively on submit and expose field plus form-level outcomes.
- Keep server validation errors associated until the relevant value changes or the next submission.
- Prevent or tolerate duplicate submission.
- Reset only after confirmed success or explicit user intent.
- Warn before discarding meaningful unsaved work according to product policy.

Do not dispatch every keystroke to a global store without a cross-form consumer, live preview, persistence, or collaboration need. If drafts persist, version and migrate them and distinguish them from committed server records.

## Context

Context transports a value through a tree; it is not automatically a complete state-management solution.

Use it for stable or subtree-owned state such as theme, locale, dependency/service instances, authenticated session view, or a reducer-owned workflow. Split contexts by responsibility and update frequency. Place providers close to consumers.

Every consumer rerender behavior depends on provider value identity and framework/compiler behavior. Avoid one context object combining rapidly changing state with stable operations. Memoize provider values only when measured or contractually needed.

Define a clear error or default when a required provider is absent. Context values in the client are not trusted authorization.

## External Stores

An external store is justified when state must exist outside the component tree, many independent consumers need fine-grained subscriptions, or non-React systems update it.

Require:

- a synchronous immutable snapshot contract compatible with the renderer;
- subscription and unsubscription;
- server snapshot behavior for SSR/hydration;
- stable selectors/equality semantics;
- isolated instances for tests and requests;
- batching or transaction behavior; and
- devtools or logging that redacts sensitive values.

Use the renderer's supported external-store subscription API rather than an ad hoc Effect subscription, which can tear or hydrate inconsistently under concurrent rendering.

## Persistence, Storage, and Hydration

Choosing URL, cookie, session/local storage, or IndexedDB; versioned persisted state; and per-request server stores, snapshot matching, and dehydrated query caches live in a reference. Read [references/persistence-and-hydration.md](references/persistence-and-hydration.md) when persisting state, reading browser storage, or rendering stores or query caches on the server.

## Concurrency and Synchronization

Assume asynchronous results can complete out of order and updates can originate from server responses, other tabs, workers, reconnects, or collaborative peers.

- Give operations identity or version.
- Cancel obsolete reads where supported and ignore stale completion.
- Define last-write-wins, compare-and-swap, merge, conflict, or CRDT semantics from the domain.
- Make retries idempotent or duplicate-safe.
- Reconcile offline queues in order with visible failure handling.
- Do not use browser timestamps alone as a trustworthy global ordering source.

Effects that mirror one state container into another are a warning sign. Prefer one authority or an adapter with explicit direction, conflict behavior, and lifecycle.

## Security and Privacy

- Treat all client state as observable and modifiable by the user.
- Enforce permissions and invariants on trusted systems.
- Minimize personal and sensitive data in memory, URLs, logs, devtools, persistence, and hydration.
- Never place secrets in query strings or ordinary storage.
- Clear user-scoped caches and stores on logout or identity change.
- Isolate tenants in keys, storage namespaces, and server-rendering instances.
- Redact state in analytics, crash reports, action logs, and time-travel tools.

Persisted feature flags or roles can guide presentation but cannot authorize behavior.

## Selectors and Performance

Entity normalization, selector design and memoization scope, and diagnosing subscription or rerender cost live in a reference. Read [references/selectors-and-performance.md](references/selectors-and-performance.md) when normalizing data, writing memoized selectors, or addressing a measured state-related performance problem. Do not add a global store to improve performance without a trace.

## Migration

For moving state between owners or replacing a store or data-fetching library, read [references/migration.md](references/migration.md) before planning the slices.

## Verification

Test invariants and observable transitions rather than library internals. Run and record what applies:

- Trace each fact in the inventory to one writable authority; search the diff for new duplicated copies, Effects that mirror one container into another, and stored derived values.
- Pure-test reducers, state machines, selectors, URL parsers, serializers, and persistence migrations; component-test controlled/uncontrolled behavior and resets.
- Integration-test providers, query caches, invalidation, optimistic rollback, URL back/forward, and persistence.
- Exercise reload, multiple tabs, offline/reconnect, account or tenant switch (no cross-user cache entries), stale or duplicate responses, and corrupted or old persisted data as relevant.
- For SSR, confirm per-request store isolation and no hydration mismatch warnings.
- Measure rerenders (React DevTools Profiler or library devtools) only when claiming a performance change.
- Run the repository's lint, type checks, and production build where applicable.

Create fresh store and cache instances per test unless shared lifetime is the behavior under test; resetting a singleton can hide cross-request leakage.

## Report

Report substantial decisions as:

```text
State-management decision:
- State inventory and categories:
- Authority and consumers:
- Lifetime, initialization, and reset:
- Transitions and invariants:
- Server freshness and invalidation:
- URL or persistence semantics:
- Concurrency and error handling:
- Security and privacy:
- Performance evidence:
- Migration plan, if any:
- Checks run (with results):
- Checks not run or only recommended:
```

Never claim verification that was not performed. Do not claim a single source of truth if multiple writable copies remain. Name the authority, explain every replica, and show how divergence is prevented or reconciled.
