---
name: git-workflow
description: Make safe, reviewable Git changes that follow the repository's conventions - atomic commits with messages that explain why, Conventional Commits when the repo uses them, branching strategy, small focused pull requests and PR descriptions, rebase vs. merge per policy, conflict resolution, changelogs, release notes, and semantic versioning. Use when committing, writing a commit or PR message, splitting a PR, resolving merge conflicts, rebasing, tagging a release, or cleaning up history. Not for CI pipeline setup (use `ci-cd`) or reviewing code (use `code-review`).
---

# Git Workflow

Produce a clean, honest history and reviewable changes that match how this repository already works: commits that each do one thing and explain why, PRs small enough to review, and no surprises for anyone sharing the branch. Git operations that affect others happen only when the user asks for them.

## Working method

1. **Learn the repository's conventions before acting.** Read CONTRIBUTING, PR templates, commitlint/husky/lefthook or pre-commit config, CODEOWNERS, release tooling (changesets, semantic-release, release-please), and recent `git log --oneline -20` to infer message style, branch naming, and merge strategy.
2. **Inspect state.** Run `git status` and `git diff` (and `git diff --staged`) before every commit. Identify which changes belong to the current task and which are unrelated or pre-existing.
3. **Stage deliberately.** Stage specific paths, or hunks with `git add -p` equivalents when available. Never sweep unrelated changes into a commit.
4. **Commit atomically** with a message in the repository's style.
5. **Keep branches current** with the base using the repository's preferred strategy, and resolve conflicts carefully.
6. **Prepare the PR** description, and push or open it only when the user asked.

## Guardrails

These are hard limits unless the user explicitly instructs otherwise for the specific action:

- **MUST NOT** push, force-push, merge, open or close PRs, create or push tags, publish releases, or delete remote branches without an explicit user request.
- **MUST NOT** force-push to shared branches (main, master, develop, release branches, or any branch others work on). On the user's own feature branch, use `--force-with-lease`, never plain `--force`, and only when asked.
- **MUST NOT** rewrite published history (rebase, amend, reset, filter) on commits others may have pulled.
- **MUST NOT** skip hooks or verification (`--no-verify`, disabling signing, bypassing commitlint). If a hook fails, fix the cause or report it.
- **MUST NOT** commit secrets, credentials, `.env` files, private keys, tokens, or large generated artifacts. Check the staged diff; if a secret was committed, stop and tell the user - removing it from history and rotating the secret are their decisions.
- **MUST NOT** use `git add -A`, `git add .`, or `git commit -a` when the working tree contains changes unrelated to the task.
- **MUST NOT** run destructive local commands (`reset --hard`, `clean -fd`, `checkout -- .`, `stash drop`, branch `-D`) that could discard the user's uncommitted work without confirming.
- **SHOULD** create a branch before committing if currently on the default branch, unless the repository's workflow commits directly to trunk and the user agrees.
- **SHOULD** follow the repository's existing style over any external convention, including this one.

## Commits

- **Atomic:** one logical change per commit that builds and passes tests on its own. Separate refactors, formatting, dependency bumps, and generated output from behavior changes (use `refactoring`).
- **Message:** a short imperative subject (about 50-72 characters), a blank line, then a body explaining why the change was needed, what alternatives were rejected, and any side effects. The diff already shows what changed.
- **Conventional Commits** only when the repository uses them (commitlint config, existing history, release tooling): `type(scope): subject`, with `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci` as appropriate, and `!` or a `BREAKING CHANGE:` footer for breaking changes. Match the scopes already used.
- Reference issues using the repository's convention (for example `Fixes #123`) and include any required trailers (sign-off, co-author).
- Amend or fixup only unpublished commits. Interactive tools may be unavailable to agents; use `git commit --fixup` plus a non-interactive autosquash only if the user wants history cleaned.

## Branching and integration

Follow the repository's model; infer it from branches, history, and docs rather than imposing one.

- **Trunk-based:** short-lived branches (hours to a couple of days), frequent integration, feature flags for incomplete work. Best default for continuous delivery.
- **GitHub flow:** feature branches off main, PR, merge, deploy from main.
- **Git flow / release branches:** long-lived develop and release branches; used where multiple supported versions or scheduled releases exist. Respect it when present; backport fixes to the documented branches.

Rebase vs. merge: use whatever the repository prefers (check settings hints, history shape, CONTRIBUTING). Rebasing a private feature branch onto the base gives linear history; merging the base into a shared branch avoids rewriting others' commits. Squash merge is a reviewer/maintainer decision, usually configured on the host.

## Pull requests

- Keep PRs small and focused: one concern, ideally reviewable in under 30 minutes. Split by preparatory refactor, then behavior change; or by layer behind a flag. Stacked PRs are fine if the team uses them.
- Use the repository's PR template if present. Otherwise include: summary of what and why, linked issue, notable design decisions, how it was tested (commands actually run vs. not run), screenshots for UI changes, risks, rollout or migration notes, and follow-ups.
- Call out breaking changes, migrations, new dependencies, and config or permission changes prominently.
- Do not claim tests passed unless you ran them.

## Resolving conflicts

1. Understand both sides: read the incoming commits (`git log --merge`, `git show`) to learn the intent of each change, not just the text.
2. Resolve to preserve both intents; do not blindly pick "ours" or "theirs" for a whole file.
3. Regenerate lockfiles and generated files with the tool rather than hand-merging them.
4. Build and run tests after resolution; conflicts that resolve cleanly can still break semantics.
5. If intent is unclear or the conflict touches code you do not understand, stop and ask. `git merge --abort` / `git rebase --abort` are safe ways back.

## Releases, changelogs, and versioning

- Use the repository's release tooling and changelog format (Keep a Changelog style, changesets, generated from Conventional Commits). Do not invent a new process.
- Semantic versioning: MAJOR for incompatible API changes, MINOR for backward-compatible features, PATCH for backward-compatible fixes. Pre-1.0 projects may treat minor as breaking; check their policy.
- Release notes are for users: group by Added / Changed / Deprecated / Removed / Fixed / Security, lead with breaking changes and migration steps, and omit internal noise.
- Create tags and publish releases only on explicit request, and verify the version, branch, and changelog first.

## Verification

Before reporting a commit or PR as ready:

- `git status` is clean of task-related changes or remaining changes are intentionally unstaged and listed.
- `git diff --staged` (or `git show` for the commit) contains only intended changes and no secrets.
- Hooks ran and passed; tests and linters relevant to the change were run, or the gap is stated.
- The branch is based on the intended base and no shared history was rewritten.

## Report

State what was done locally (branch, commits with subjects), what was intentionally not done (push, PR, tag) and is awaiting user approval, any unrelated changes left untouched, and the proposed PR description or release notes when relevant. Separate hooks, tests, and linters actually run (with results) from those not run or only recommended; never claim checks passed that were not run.
