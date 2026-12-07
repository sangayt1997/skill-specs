---
name: secure-coding
description: Implement or review application code that handles untrusted input or sensitive data: injection (SQL, command, template), XSS, path traversal, file handling, deserialization, secrets in code or logs, cryptography misuse, least privilege, and fail-safe behavior. Use for code-level security fixes and reviews of a file or pull request, and for leaked-secret cleanup. Not for design-level threat analysis (use `threat-modeling`), API-specific controls (use `api-security`), identity and access policy (use `authentication`, `authorization`), or third-party packages (use `dependency-security`).
---

# Secure Coding

Make the secure path the ordinary path and keep security claims tied to explicit threats and verification.

## Working method

1. Identify assets, actors, entry points, trust boundaries, privileges, sensitive data, abuse cases, and failure impact. For design-level analysis across a system, use `threat-modeling`; for endpoint-specific controls, use `api-security`.
2. Inspect repository security conventions, supported versions, data classification, and existing maintained libraries.
3. Translate threats into testable requirements and enforce them at the boundary closest to the protected resource.
4. Implement least privilege, deny-by-default behavior, bounded resource use, and safe failure.
5. Review data flows and dangerous sinks; test misuse and negative cases as well as success.
6. Document assumptions, evidence, and unresolved risk without overstating assurance.

## Guardrails

- Never invent cryptographic algorithms, password hashing, token formats, escaping routines, or random generators.
- Never hardcode or log secrets; do not commit real credentials even temporarily.
- Validation and sanitization are context-specific. Encode at the output sink and parameterize interpreters.
- Authentication is not authorization; permission must be checked for the specific resource and action.
- Do not weaken certificate validation, signature verification, sandboxing, or security headers to make a test pass.
- Security review does not authorize scanning, exploitation, disclosure, production access, or unrelated remediation.

## Input and injection

Treat request data, files, headers, database content, queues, caches, environment variables, configuration, third-party responses, and serialized objects as untrusted when they cross a boundary. Validate type, structure, length, range, encoding, and allowed values before costly work.

Use parameterized SQL and safe APIs for commands, templates, paths, LDAP, expressions, and other interpreters. When dynamic identifiers are unavoidable, map them through strict allowlists. Encode output for its exact HTML, attribute, URL, JavaScript, CSS, shell, log, or protocol context; these encodings are not interchangeable.

Avoid evaluating untrusted code or deserializing into arbitrary types. For file handling, validate actual content and size, generate server-side names, prevent traversal and symlink races, store outside executable roots, scan when required, and serve with safe content disposition/type.

## Authorization and data protection

Enforce access at every object and operation boundary with trusted server-side context. Prevent mass assignment through explicit writable models. Minimize collected, returned, cached, and logged data. Classify retention and deletion requirements.

Use encryption in transit and at rest according to the threat model, with maintained libraries and managed keys. Encryption does not replace authorization. Compare authentication material in constant time through library primitives where relevant. Use cryptographically secure randomness for security tokens with adequate entropy and expiry.

Store passwords with a current purpose-built password hashing function and tunable work factors; never reversible encryption or general hashes. Keep keys separate from ciphertext and plan rotation, revocation, and loss.

## Network and server-side risks

For outbound requests, restrict destinations, protocols, ports, redirects, DNS/IP resolution, response size, and timeout to prevent SSRF and exhaustion. Block internal, link-local, loopback, and cloud metadata destinations unless explicitly required through a controlled broker. Treat upstream responses as hostile input.

Set bounded timeouts, concurrency, recursion/nesting, decompression, regex work, and memory. Retries must be bounded and idempotent. Avoid detailed errors that reveal internals while retaining correlation for operators.

For web code, use framework protections for output encoding, CSRF, cookies, content security policy, clickjacking, and CORS according to architecture. CORS is not access control. Keep redirect destinations allowlisted or relative.

## Secrets, logging, and failure

Load secrets through the project's approved runtime mechanism, scope them narrowly, rotate them, and prevent exposure in child processes, crash dumps, telemetry, URLs, and build artifacts. On suspected exposure, report it and follow the authorized rotation process; deleting a committed secret does not revoke it. MUST NOT rewrite git history, force-push, or revoke/rotate credentials without explicit user authorization for that repository or credential, and never echo the secret value in output.

Log security-relevant outcomes with stable codes, actor/resource references safe for the audience, and correlation IDs. Avoid sensitive payloads and log injection; structure fields rather than concatenating untrusted text. Fail closed for security decisions, but design availability controls so attackers cannot cheaply cause global denial.

## Verification

- Write negative tests for each fixed sink: injection payloads (quotes, comment sequences, shell metacharacters, template syntax), traversal paths (`../`, encoded and absolute forms, symlinks), XSS payloads in each output context, oversized and malformed input, unauthorized and cross-tenant access, replay, and timeout cases. Confirm each fails safely before and after the fix where feasible.
- Run the project's static analysis/SAST and linters (for example Semgrep, CodeQL, Bandit, or ESLint security rules if configured) on changed files and triage new findings.
- Run a secret scanner (for example gitleaks or trufflehog, if available) over the diff and, for leaked-secret cleanup, over history.
- Grep the change for dangerous sinks (`eval`, shell execution, string-built SQL, raw HTML insertion, unsafe deserialization) and confirm each remaining use is justified.
- Run focused fuzzing or dynamic testing only against local or explicitly authorized targets.
- Review generated code and configuration too.

## Report

Report assets and boundaries, threats considered, controls and their enforcement points, sensitive-data handling, configuration/deployment assumptions, limitations, and prioritized residual risks. List negative tests and tools actually run (with results) separately from checks not run or only recommended; never claim a vulnerability is fixed or absent without a test or analysis that shows it.
