---
name: api-security
description: Implement, test, or review security controls on exposed APIs - REST, GraphQL, RPC, webhooks, and events: object, property, and function-level authorization (IDOR/BOLA), mass assignment, rate limits and resource abuse, SSRF, webhook verification, CORS, inventory, and unsafe upstream consumption. Use when hardening or security-reviewing endpoints. Not for system-wide threat modeling (use `threat-modeling`), designing the authorization model (use `authorization`), login and session flows (use `authentication`), or contract design (use `api-design`).
---

# API Security

Secure every exposed object, field, operation, resource, and business flow according to its own risk.

## Working method

1. Inventory endpoints, versions, protocols, environments, data classes, callers, credentials, and upstream/downstream integrations.
2. Draw trust boundaries and abuse cases: unauthorized object/property/function access, automation, replay, injection, SSRF, exhaustion, and compromised upstream data. For a full system-level model, use `threat-modeling`.
3. Define authentication, authorization, validation, quotas, transport, error, logging, and lifecycle controls as testable requirements.
4. Reuse maintained security components and existing project policy; do not invent cryptography or token formats.
5. Test with multiple identities, roles, tenants, object ownership states, malformed inputs, and resource pressure.
6. Verify deployed configuration and inventory, not code alone.

## Guardrails

- Authentication never implies authorization. Check permission on every requested object and field at the operation boundary.
- Never accept tenant, owner, role, price, privilege, or other protected fields through unrestricted object binding.
- Reject unknown or disallowed fields when safe compatibility permits; use explicit input and output schemas.
- Do not put credentials or sensitive data in URLs, errors, logs, traces, or cache keys.
- Rate limiting is defense in depth, not an authorization control.
- MUST NOT run dynamic security tests (fuzzing, load or rate-limit probing, SSRF payloads, authorization bypass attempts) against any deployed environment without explicit user authorization naming the target host and scope; never against third-party services or systems beyond that target.
- Use dedicated test identities for multi-identity tests; never use real users' credentials or tokens, and never print tokens, keys, or signing secrets in output.

## Identity and authorization

Validate credentials and tokens with the correct issuer, audience, signature algorithm, expiry, not-before, and intended token type. Support key rotation and reject algorithm/key confusion. Prefer short-lived scoped credentials and secure transport. For browser clients, account for cookie security and CSRF according to the authentication mechanism.

Enforce:

- **object-level authorization** whenever an identifier selects data;
- **property-level authorization** for every readable and writable field;
- **function-level authorization** for privileged operations;
- tenant isolation in queries and storage, not by obscuring identifiers.

Centralize policy while retaining resource context. Test deny-by-default, cross-user, cross-role, cross-tenant, archived/disabled objects, bulk operations, and alternate endpoints that reach the same effect.

## Inputs, outputs, and protocols

Validate shape, type, length, range, encoding, multiplicity, nesting depth, and content type before expensive processing. Parameterize database operations and encode output for its destination. Bound GraphQL depth/complexity and batching; constrain RPC message size and streaming lifetime.

Return only fields required by the contract. Use a stable safe error shape, avoid stack traces and authorization-sensitive distinctions, and retain a correlation ID. Ensure caches vary by all authorization-relevant inputs and do not store private responses publicly.

## Resource and business-flow abuse

Limit request size, decompression ratio, page size, query complexity, concurrency, processing time, response size, upload size, and downstream fan-out. Apply quotas at the meaningful identity—account, tenant, credential, device, or IP—with fair failure behavior.

Identify valuable workflows such as signup, purchase, reservation, verification, password reset, export, and messaging. Use workflow state validation, idempotency, replay protection, velocity controls, risk signals, and human challenges proportionately. Avoid controls that lock out legitimate users without recovery.

## Outbound calls and webhooks

Treat third-party API responses as untrusted: validate schema and bounds, use TLS verification, timeouts, bounded retries, circuit breaking, and least-privilege credentials. For user-influenced URLs, prevent SSRF with strict scheme/host/port policy, safe DNS/IP resolution across redirects, blocked private/link-local/metadata ranges, egress controls, and response limits.

Authenticate webhooks with a maintained signature scheme over raw bytes, constant-time verification, freshness, replay prevention, and key rotation. Acknowledge and process idempotently; never assume delivery exactly once.

## Inventory, configuration, and testing

Maintain an authoritative specification and inventory of hosts, endpoints, versions, owners, exposure, and retirement dates. Remove debug, legacy, and undocumented endpoints. Configure CORS narrowly; it is a browser read policy, not API authorization.

## Verification

Run these locally or against the authorized test environment, as automated tests where possible:

- Negative authorization with at least two identities and two tenants: request, update, and delete each other's objects by ID, and confirm denial (and no side effect) on every endpoint and alternate path that reaches the same data.
- Mass assignment: send protected fields (role, tenant, owner, price, status) in create/update payloads and confirm they are rejected or ignored and unchanged in storage.
- Schema fuzzing and malformed input: wrong types, oversize bodies, deep nesting, unknown fields, malformed or expired tokens, wrong audience or algorithm.
- Resource limits: maximum page size, GraphQL depth/complexity, upload size, and rate limits return the documented error without stack traces.
- Replay and webhooks: duplicate or stale signed requests and tampered bodies are rejected.
- SSRF: user-supplied URLs pointing at loopback, private, link-local, metadata addresses, and redirects to them are refused.
- Inspect deployed CORS, security headers, and exposed routes (for example, compare the route table to the spec) rather than trusting code alone.

## Report

Report the threat model, inventory scope, identity and authorization controls, schema/resource/business-flow protections, outbound trust, deployed configuration assumptions, monitoring, and residual risks. List tests and probes actually run (with target environment and results) separately from checks not run or only recommended; never claim an endpoint is protected unless a negative test was run against it.
