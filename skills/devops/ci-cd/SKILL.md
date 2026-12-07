---
name: ci-cd
description: Design, implement, harden, or review CI/CD pipelines (GitHub Actions, GitLab CI, Jenkins, and similar): stages, token permissions, secrets and short-lived credentials, untrusted fork contributions, caching, artifacts and provenance, required checks, and promotion gates. Use when editing workflow files or changing pipeline behavior; never trigger external releases without authorization. Not for executing a specific rollout (use `deployment`), provisioning infrastructure (use `infrastructure-as-code`), or Dockerfile content (use `docker`).
---

# CI/CD

Create fast, reproducible, least-privilege pipelines whose artifacts can be traced to reviewed source.

## Working method

1. Inventory branch rules, trust boundaries, event triggers, required checks, environments, runners, secrets, artifact stores, and current commands.
2. Separate untrusted validation from privileged publishing or deployment.
3. Order stages for fast feedback: deterministic static checks, focused tests, broader tests, build, package, scan, attest, then authorized promotion.
4. Build an immutable artifact once and promote that same digest through environments.
5. Add concurrency, timeout, retry, caching, and cleanup controls with explicit semantics.
6. Test pull-request, mainline, tag, manual, failure, and cancellation paths as relevant.

## Guardrails

- MUST NOT trigger, re-run, or approve releases, deployments, publishing jobs, or tag pushes (for example `gh workflow run`, `gh run rerun` on a release workflow, pushing a release tag, approving a protected environment) without explicit user authorization for that specific workflow and target. Editing a pipeline is not authorization to run it.
- MUST NOT create, rotate, print, or echo secrets; never add debug steps that dump the environment or secret values to logs.
- Grant the workflow token and job credentials only the permissions they need; default to read-only.
- Never expose secrets to untrusted fork code or interpolate untrusted event data into shell scripts.
- Pin third-party workflow code to reviewed immutable revisions where the platform supports it, and retain human-readable update context.
- Prefer short-lived federated credentials over static cloud keys; scope environments and require approvals for sensitive targets.
- Treat caches and artifacts from untrusted contexts as potentially poisoned. Separate trust domains and validate provenance.
- Do not let a pull request modify the privileged workflow that executes it with secrets.

## Reproducibility and artifacts

Pin toolchain and dependency inputs according to ecosystem practice. Record source revision, build parameters, dependency lockfiles, builder identity, and artifact digest. Generate an SBOM and provenance when the project or threat model warrants it. Sign or attest release artifacts through a protected identity.

Avoid rebuilding per environment. Configuration belongs at deployment/runtime unless it truly changes the artifact. Define artifact retention, access, immutability, and cleanup.

## Pipeline behavior

Jobs must have bounded timeouts and cancellation. Use concurrency groups to cancel obsolete validation while never canceling a release mid-mutation without a safe resume path. Retry only demonstrably transient idempotent operations with a limit and visible original failure.

Cache immutable or validated inputs by exact keys. Do not cache secrets, credentials, or mutable build outputs across trust boundaries. Ensure a cache miss preserves correctness.

Make required checks stable: avoid matrix job names that change unexpectedly and block branch rules. Explicitly define skipped-job behavior and ensure conditional paths cannot report success without performing required validation.

## Delivery controls

Separate continuous delivery (deployable artifact always ready) from continuous deployment (automatic production release). Use protected environments, separation of duties where required, change records, and promotion policies. A pipeline edit does not itself authorize executing a deployment.

Verify health after promotion and expose a safe rollback or roll-forward action. Database compatibility, feature flags, and irreversible operations need their own gates.

## Verification

Run what the environment allows; record each command and its result.

- **Syntax and policy lint**: run the platform linter (for example `actionlint` for GitHub Actions, `glab ci lint` or the CI Lint API for GitLab, the Jenkins declarative linter) and a workflow security scanner such as `zizmor` if available.
- **Commands**: run the pipeline's underlying build/test/package commands locally with the pinned toolchain to confirm they pass outside CI.
- **Permissions**: read the effective token permissions per job (workflow-level default plus job overrides) and confirm each write scope is needed; check that secrets and environments are reachable only from trusted events (no secrets on `pull_request` from forks; no checkout of PR head code in `pull_request_target` or similar privileged triggers).
- **Injection**: grep `run:`/script blocks for direct interpolation of event data (titles, branch names, commit messages); require passing them through environment variables.
- **Pinning**: confirm third-party actions/images are pinned to full commit SHAs or digests with a version comment.
- **Paths**: where safe, exercise pull-request, failure, cancellation, missing-secret, and skipped-job paths on a branch or fork, and confirm required checks still report correctly. Do not exercise release or deploy paths without authorization.
- Track queue time, duration, success, flakiness, deployment frequency, lead time, failure rate, and recovery time without gaming metrics.

## Report

Hand back triggers, trust model, permission map, stages and gates, artifact identity/provenance, cache and concurrency semantics, deployment authority, rollback path, and remaining risks. List checks run with their results separately from checks not run or only recommended (for example paths that need a real fork PR or protected environment to exercise). Never claim a workflow was validated in CI unless a run was observed. State that no release or deployment was triggered, or name the authorized one.
