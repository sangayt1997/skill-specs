# Next.js Environment, Deployment, Observability, and Upgrades

## Environment Variables and Runtime Boundaries

Treat variables exposed to the browser through public prefixes or inlined build configuration as public forever. Never place secrets, privileged endpoints, or private tokens there.

- Validate required server configuration at startup or build stage appropriate to the runtime.
- Understand whether a value is captured at build time or read at request time.
- Keep server and client configuration schemas separate.
- Do not log secret-bearing configuration.
- Verify Node, edge, serverless, worker, and static-export compatibility of every dependency.

Avoid custom servers unless a concrete requirement outweighs lost optimizations and platform portability.

## Deployment and Observability

Confirm the host supports the selected output, runtime, streaming, cache, image optimization, filesystem, and background behavior. Define build artifact ownership, migrations, environment promotion, release health, and rollback or roll-forward.

Use the supported instrumentation convention for server startup and telemetry. Observe route latency, server errors, actions, handlers, cache outcomes, downstream calls, Web Vitals, and deployment version with privacy-safe correlation.

Serverless and edge execution may have cold starts, time limits, regional data latency, connection constraints, and ephemeral filesystem. Test the deployed topology rather than assuming local Node behavior.

## Upgrades and Migration

For a version or router migration:

1. Read the official upgrade guide for every crossed major version.
2. Before running supported codemods, confirm existing work is committed or isolated (ask the user; do not commit on their behalf without authorization).
3. Inventory deprecated and experimental APIs, configuration, runtimes, and caching assumptions.
4. Apply mechanical changes separately from behavior changes.
5. Test caching, mutations, async request APIs, routing, metadata, errors, proxy/middleware, and deployment.
6. Inspect bundle and production build differences.
7. Remove compatibility shims only after all callers migrate.

Do not combine a router rewrite, design-system rewrite, state-library replacement, and major framework upgrade in one unreviewable change.
