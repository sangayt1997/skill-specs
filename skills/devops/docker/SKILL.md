---
name: docker
description: Create, optimize, harden, or review Dockerfiles, build contexts, and container images for reproducibility, minimal attack surface, correct runtime behavior, and efficient caching. Use for writing or reviewing Dockerfiles, shrinking images, multi-stage builds, build secrets, non-root users, signal handling, and local container development flows. Not for Kubernetes manifests or Helm (use `infrastructure-as-code`), image build pipelines (use `ci-cd`), or rolling out images (use `deployment`).
---

# Docker

Produce a small, reproducible runtime image that contains only what the application needs. For Kubernetes manifests or Helm charts, use `infrastructure-as-code`; for image build pipelines, use `ci-cd`.

## Workflow

1. Inspect application build/run commands, native dependencies, target CPU/OS, runtime filesystem needs, ports, signals, and existing orchestration.
2. Choose a trusted maintained base compatible with required libc, certificates, timezone, and debugging needs.
3. Separate dependency, build, test, and runtime stages; copy only runtime artifacts into the final stage.
4. Minimize build context with `.dockerignore` and arrange stable dependency layers before frequently changing source.
5. Run as a non-root user with explicit work directory, entrypoint/command, and writable paths.
6. Build cleanly, inspect history/config, run tests, scan, and verify startup, shutdown, and target architecture.

## Guardrails

- MUST NOT push, tag-and-push, or publish images to any registry, or delete registry images or tags, without explicit user authorization for that registry and repository. Local builds and runs are fine.
- MUST NOT run `docker system prune`, remove volumes, or stop/remove containers the task did not create without explicit authorization; they may hold someone's data.
- Never place credentials in `ARG`, `ENV`, copied files, image layers, or build logs. Use supported secret mounts and runtime secret delivery.
- Do not copy the repository wholesale before reviewing sensitive and irrelevant files.
- Use trusted bases and immutable digests where reproducibility requires them; keep a controlled process to refresh security patches.
- Remove compilers, package managers, shells, and caches from runtime unless operationally required.
- Run without root where feasible; drop capabilities, use read-only filesystems, and prevent privilege escalation at deployment.
- Scanning informs risk but does not prove exploitability or safety; triage findings against reachable contents and update policy.

## Dockerfile design

Pin application dependencies with ecosystem lockfiles. Combine package-index refresh and installation in the same layer where relevant, install only required packages, and remove caches. Use multi-stage builds to avoid leaking build tooling or secrets.

Use `COPY` rather than `ADD` unless archive extraction or remote-source semantics are explicitly wanted and reviewed. Use exec-form entrypoints so the application receives signals. If a wrapper is necessary, it should use strict error handling and replace itself with the application process.

Declare health checks only when the deployment platform uses them meaningfully; a Dockerfile health check is not a substitute for orchestration readiness. Do not bake environment-specific configuration into a reusable artifact.

## Runtime behavior

Containers should tolerate replacement and store durable state in explicit external volumes or services. Define writable paths, temporary storage, UID/GID expectations, file ownership, certificates, locale, timezone, and memory/CPU behavior. Handle PID 1 signal forwarding and zombie reaping where child processes exist.

Do not assume `localhost` reaches sibling containers. Use named networks and service discovery. Avoid binding development services publicly unless requested.

## Build quality

Use cache mounts only when a clean build remains correct. Support deterministic multi-platform builds when required and verify native dependencies. Attach labels, source revision, SBOM, and provenance according to the release process. Rebuild regularly so immutable images include maintained dependencies.

## Verification

Run what the environment allows; record each command and its result.

- **Clean build**: build with `--no-cache` (or `--pull --no-cache`) from the real context; confirm `.dockerignore` excludes `.git`, `.env*`, keys, local dependency folders, and build output (check the context size the builder reports).
- **Secrets in layers**: inspect `docker history --no-trunc <image>` and `docker image inspect <image>` (Env, Labels, Cmd) for credentials, tokens, or private URLs; if a secret ever touched a layer, treat it as leaked and say so.
- **Non-root**: `docker image inspect --format '{{.Config.User}}' <image>` is a non-root user (or `docker run --rm --entrypoint id <image>` shows a non-zero UID where the image has `id`); the app starts with a read-only root filesystem (`--read-only` plus declared `--tmpfs`/volume paths) where that is the target.
- **Shutdown**: start the container, `docker stop` it (SIGTERM), and confirm it exits well within the stop timeout with exit code 0 or 143, not 137 (killed after timeout). Check child processes are reaped when a wrapper or process manager is used.
- **Startup and config**: run with only the documented environment variables; confirm missing required config fails fast with a clear message and the health endpoint/command responds.
- **Size and platform**: record `docker image ls` size before/after; confirm `docker image inspect --format '{{.Os}}/{{.Architecture}}'` matches each target platform, and run native-dependency smoke tests on each platform built.
- **Scan**: run the project's configured scanner (for example Trivy, Grype, or Docker Scout) if available, and triage findings against what is actually in the runtime stage.

## Report

Hand back:

- Base image and digest/refresh strategy, stages, runtime user/permissions, writable paths, and secrets handling.
- Image size before/after, target platforms, and runtime assumptions (ports, signals, mounts, config).
- Checks run with their results (commands and observed output), kept separate from checks not run or only recommended (for example multi-arch tests without an emulator, registry scanning). Never claim a check passed that was not performed.
- Confirmation that no image was pushed or published, or the exact authorized target if one was.
- Remaining risks and the update path for base and dependency patches.
