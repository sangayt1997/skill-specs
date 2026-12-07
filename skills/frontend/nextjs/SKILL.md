---
name: nextjs
description: Implement, refactor, debug, or review Next.js applications with version-appropriate App Router or Pages Router APIs: server and client components, 'use client' boundaries, data fetching, caching and revalidation, Server Actions, route handlers, middleware or proxy, metadata, and deployment. Use for any Next.js-specific work; inspect the installed version first because conventions change between releases. Not for framework-agnostic React behavior (use `react`) or search strategy (use `seo`).
---

# Next.js

Build Next.js features that match the repository's installed version, router, runtime, and hosting model. Use framework primitives where they clarify ownership and delivery, while preserving standard React and web-platform behavior.

Next.js changes materially between versions. Treat the local package manifest, lockfile, configuration, and version-matched official documentation as authoritative. Do not copy caching, request API, middleware/proxy, or experimental-feature guidance from another major version.

## Working Method

1. Establish version and router context (see below) from `package.json`, the lockfile, `next.config.*`, TypeScript configuration, scripts, and deployment adapter.
2. Read nearby routes, layouts, data modules, actions, handlers, tests, and conventions before editing.
3. Classify the requirement by route, execution environment, data authority, freshness, interactivity, and security.
4. Keep server execution as the default in App Router; introduce the smallest client boundary required by interaction or browser APIs.
5. Define loading, errors, not-found, authorization, caching, invalidation, metadata, and accessibility along with the success path.
6. Verify production behavior (see Verification) and report version-sensitive assumptions.

Do not upgrade Next.js, switch routers, enable an experimental or opt-in feature, or change deployment platform unless requested or required and authorized. For framework-agnostic component and hook behavior (use `react`); for type modeling (use `typescript`); for localized routing and message catalogs (use `internationalization`); for session and identity design (use `authentication`).

## Guardrails

- **MUST** verify installed versions before selecting an API or assuming a default.
- **MUST** enforce authentication, authorization, validation, and sensitive data filtering in trusted server code at every public entry point.
- **MUST** make cache scope, freshness, invalidation, and user/tenant isolation explicit.
- **MUST** keep secrets and server-only modules out of client dependency graphs.
- **MUST** handle expected errors, uncaught exceptions, loading, and missing resources deliberately.
- **MUST NOT** mark a broad layout or feature tree with `'use client'` merely to make one leaf interactive.
- **MUST NOT** call the application's own Route Handler over HTTP from server code when the owned data-access function can be invoked directly.
- **MUST NOT** assume old implicit `fetch` caching rules apply to newer Next.js configurations.
- **MUST NOT** use Proxy, Middleware, layouts, or hidden UI as the only authorization control.
- **MUST** obtain explicit user authorization for the specific target before deploying, changing production environment variables or hosting configuration, running data migrations, or triggering revalidation against a production deployment. Never print, log, or commit secret values from `.env*` files.
- **SHOULD** keep route files thin and move domain/data policy into owned server modules.

## Establish Version and Router Context

Before coding, record:

- Next.js and React versions;
- package manager and lockfile;
- App Router, Pages Router, or mixed migration;
- Node.js, edge, static export, or platform-specific runtime;
- `cacheComponents`, output mode, base path, internationalization, image, and experimental configuration;
- deployment platform and supported capabilities; and
- existing lint, type, test, and build commands.

Search current official documentation scoped to that version when behavior is uncertain. In particular, verify asynchronous request APIs (since Next.js 15, `cookies()`, `headers()`, `draftMode()`, `params`, and `searchParams` are async; confirm whether synchronous compatibility remains in the installed version), route segment configuration, caching defaults, revalidation signatures, Server Actions, Proxy/Middleware naming, runtime support, and codemods.

Do not migrate Pages Router code to App Router opportunistically. Mixed applications need clear ownership and tests for navigation and shared assets across both routers.

## App Router Structure

Use route groups, private folders, and colocation to organize without changing URLs where supported. Keep special files semantically focused:

- `layout` for persistent shared UI and providers;
- `page` for route entry content;
- `loading` for segment fallback behavior;
- `error` for unexpected segment failures;
- `not-found` for missing resources;
- `route` for HTTP endpoints;
- `template` only when remount semantics are intentional; and
- metadata files or APIs for document and discovery metadata.

Layouts persist across navigation, so do not rely on them rerunning for request-sensitive authorization or transient state. Avoid putting unrelated data access in the root layout because it affects every route and can widen dynamic behavior.

Validate dynamic segments at the boundary. Decode and normalize parameters once, distinguish invalid input from an absent resource, and return the correct navigation or HTTP outcome.

## Server and Client Components

In App Router, pages and layouts are Server Components by default. Keep them server-side when they:

- fetch trusted data close to its source;
- use secrets, database clients, filesystem, or server-only dependencies;
- render noninteractive content;
- reduce shipped JavaScript; or
- compose server-rendered content and client interaction islands.

Use a Client Component when it needs state, event handlers, effects, browser APIs, client context, or client-only library behavior.

`'use client'` defines a module-graph boundary: its imports become eligible for the client bundle. Put it at narrow entry points and pass server-rendered content through composition where possible. Props crossing from server to client must satisfy React serialization rules and must contain only data the browser is allowed to receive.

Do not import a server-only module through a client graph. Use server-only guards supported by the project to make accidental imports fail early. Keep environment-neutral utilities free of `window`, server credentials, and runtime-specific side effects.

## Data Access

Fetch data at the layer that owns the route's rendering and security behavior.

- Call databases, CMS clients, or internal services directly from Server Components or server data modules when appropriate.
- Parallelize independent reads by starting them together or by composing sibling async components.
- Use `Suspense` and streaming around meaningful independent regions, not every function.
- Avoid sequential waterfalls created by awaiting data high in the tree before unrelated work starts.
- Return minimal data-transfer objects rather than full records.
- Validate untrusted responses and inputs where failure or abuse matters.

Place data authorization in a server data-access layer or the operation itself so every caller receives the same enforcement. A layout redirect and conditional navigation are user experience controls, not security boundaries.

## Caching and Rendering

Derive caching from data semantics:

- who may share the value;
- how stale it may be;
- what event makes it obsolete;
- whether read-your-writes is required;
- where the cache exists; and
- how invalidation reaches affected routes and clients.

Caching defaults have changed across recent Next.js majors. As orientation only: Next.js 14 and earlier App Router cached `fetch` by default; Next.js 15 made `fetch` requests and `GET` Route Handlers uncached by default; Next.js 16 with Cache Components (`cacheComponents` enabled) makes caching opt-in through `'use cache'`, `cacheLife`, and `cacheTag`. Confirm the installed version's defaults, enabled flags, and API signatures in its official documentation before writing cache code, and never combine examples across these models.

Cache only data safe to share for the cache key. Treat cookies, headers, identity, permissions, locale, tenant, and feature flags as potential personalization inputs. Never place per-user data in a shared cache unless identity is correctly part of its isolation model and the API explicitly supports it.

Use:

- static output for content stable and shareable at build/revalidation time;
- dynamic request rendering for request-specific or freshness-critical content;
- cached components/functions for deliberately reusable work; and
- streaming for dynamic regions that can arrive independently without breaking layout or accessibility.

Measure build duration, cache cardinality, invalidation fan-out, server latency, origin load, and stale behavior. Caching is a correctness decision as well as an optimization.

## Invalidation and Read-Your-Writes

After mutation, identify exactly which cached data and rendered routes are stale.

- Prefer domain-oriented tags over broad path invalidation where supported and maintainable.
- Use immediate expiry/read-your-writes mechanisms for a user who must see their own update. Invalidation APIs and signatures differ by version (for example, Next.js 16 added `updateTag` for Server Actions and changed `revalidateTag`); check the installed version's API reference.
- Use stale-while-revalidate behavior only when temporary staleness is acceptable.
- Use router refresh for the client/server view relationship it actually refreshes; do not assume it purges every server cache.
- Avoid invalidating the entire application for one entity.
- Prevent untrusted callers from invoking revalidation webhooks without authentication and replay controls.

Test create, update, delete, concurrent modification, failed mutation, browser back/forward, and a second session. Verify both the initiating user and other consumers observe the intended freshness.

## Server Actions and Server Functions

Treat every remotely invokable server function as a public mutation boundary even when referenced from a component.

- Authenticate and authorize inside the function or called data layer.
- Validate and normalize all arguments and `FormData` on the server.
- Use CSRF/origin protections provided by the framework and hosting model; verify custom proxying does not defeat them.
- Return structured expected outcomes for validation and business conflicts.
- Throw unexpected failures so the appropriate error boundary and telemetry handle them.
- Make retryable mutations idempotent or reject duplicates safely.
- Revalidate only after durable success.
- Redirect outside control flow that would accidentally catch framework navigation signals, according to the installed API.

Use native forms and progressive enhancement where possible. Preserve values, associate errors, expose pending state, prevent accidental duplicate submission, and keep a non-JavaScript path when the product requires it.

Do not use Server Actions as a general-purpose public API for external clients. Choose Route Handlers or an owned service contract when independent HTTP consumers need a stable protocol.

## Route Handlers

Use Route Handlers for externally callable HTTP endpoints, webhooks, streaming responses, or protocol boundaries. They are public endpoints even when only the frontend calls them: authenticate, authorize, validate, and test them as contracts. Read [references/route-handlers.md](references/route-handlers.md) when adding or changing a handler or webhook.

## Proxy and Middleware

Use the version-appropriate convention. Next.js 16 introduced the `proxy` file convention for this network-boundary role and deprecated `middleware`; earlier versions support only `middleware`, and the two can differ in supported runtime. Check the installed version's docs for the file name, export name, and runtime before creating, renaming, or codemodding the file.

Use this layer for lightweight request routing, redirects, headers, locale hints, or optimistic session checks when justified. Keep database access, heavy computation, and definitive authorization in server operations or data access.

Limit matchers precisely. Test static assets, framework internals, API endpoints, prefetch requests, bots, and redirect loops. Do not assume the same runtime modules are available as in application server code.

## Authentication and Authorization

Prefer a maintained authentication library compatible with the installed version unless the user explicitly requires a custom scheme.

- Set secure cookie attributes and session lifetime deliberately.
- Rotate, revoke, and refresh sessions safely.
- Centralize secure authorization in a data-access layer or domain operation.
- Return minimal DTOs containing only authorized fields.
- Recheck permissions for every Server Action and Route Handler.
- Prevent user existence, role, and resource identifiers from leaking through errors or cached content.
- Treat client context and hidden controls as presentation only.

Avoid expensive authentication queries repeated across one render. Use request-scoped deduplication where supported without turning authorization into an incorrectly shared cache.

## Error, Loading, and Missing States

Model expected outcomes as values: validation failures, conflicts, empty results, and ordinary dependency responses. Use `notFound` only for genuinely absent resources and redirect for deliberate navigation.

Let unexpected render failures reach the nearest useful `error` boundary. Scope boundaries so users retain navigation and unaffected work. Error boundary files are Client Components; log safely, present recovery, and do not expose server details or opaque digest data as user instructions.

Loading UI should reserve final layout, expose meaningful status, remain accessible, and avoid skeletons for responses too fast to perceive. Place Suspense boundaries around regions that can truly complete independently. A fallback should not hide navigation or essential context.

Test failures thrown before streaming, after streaming begins, in client events, in Server Actions, and in Route Handlers because transport and status behavior differ.

## Metadata, Assets, and Links

Metadata APIs and files, canonical/robots/sitemap/social images, structured data escaping, and `next/image`, `next/font`, `next/script`, and `Link` usage live in a reference. Read [references/metadata-and-assets.md](references/metadata-and-assets.md) when changing route metadata, images, fonts, third-party scripts, or internal links. For search strategy (use `seo`).

## Environment Variables and Runtime Boundaries

Variables exposed through public prefixes (such as `NEXT_PUBLIC_`) or inlined build configuration are public forever; never place secrets there. Read [references/deployment-and-upgrades.md](references/deployment-and-upgrades.md) for build-time versus request-time values, configuration validation, and runtime compatibility.

## Performance and Navigation Accessibility

Client-boundary and bundle discipline, streaming without layout shift, what to measure, and focus/announcement/hydration behavior on client navigation live in a reference. Read [references/performance-and-accessibility.md](references/performance-and-accessibility.md) when optimizing a route or changing navigation, loading, or hydration behavior. Do not enable caching or partial rendering without a freshness and invalidation model.

## Testing

Use the repository's established stack. Cover domain and data logic; server data access, authorization, validation, and cache keys; Client Component interaction and accessibility; Server Actions and Route Handlers as public boundaries; routing, parameters, metadata, loading, error, and not-found states; direct request, refresh, client navigation, back/forward, and deep links; and stale-client behavior after deployment.

Mock the network at an owned boundary rather than mocking Next.js internals broadly. Development mode differs in caching, rendering, effects, and optimization; validate production output before concluding. For diagnosing a failing test (use `debugging`).

## Deployment, Observability, and Upgrades

Host capability checks, instrumentation, serverless/edge constraints, and the version or router migration procedure live in a reference. Read [references/deployment-and-upgrades.md](references/deployment-and-upgrades.md) when changing environment configuration, output mode, runtime, hosting, telemetry, or upgrading Next.js or migrating routers.

## Verification

Before finishing, run and record:

1. Run formatting, linting, type checks, focused tests, and the production build (`next build` through the repository's script); read the build's route output for the static/dynamic classification of changed routes.
2. Exercise success, pending, empty, expected-error, unexpected-error, unauthorized, and missing states against a production server (`next start` or the target adapter), not only `next dev`.
3. Verify direct and client navigation, refresh, deep links, metadata, focus, and responsive accessibility.
4. Inspect client bundles for server leakage and unintended client expansion.
5. Test cache isolation, freshness, mutation invalidation, and another user/session where relevant.
6. Verify target runtime and deployment behavior only in an environment the user has authorized; otherwise mark it not run.
7. Review the diff for unrelated generated files or build artifacts.

## Report

```text
Next.js change:
- Installed Next.js/React versions and router:
- Runtime and deployment assumptions:
- Route and server/client boundaries:
- Data authority, caching, and invalidation:
- Authentication and authorization:
- Loading, error, and metadata behavior:
- Checks run (with results):
- Checks not run or only recommended:
- Version-sensitive risks or unverified host behavior:
```

Never claim verification that was not performed. Never describe a change as statically rendered, dynamically rendered, cached, edge-compatible, or production-ready unless the version-matched build and runtime evidence support it.
