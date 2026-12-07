# Plan: <change title>

## Goal

<One paragraph: what changes for whom, linked requirement or ticket.>

Acceptance criteria:

- [ ] AC1 ...
- [ ] AC2 ...

## Context inspected

- Stack and versions: ...
- Similar existing feature followed: `path/to/example`
- Build / test commands: `...`
- Not confirmed: <external consumers, production data shape, etc.>

## Impact map

| Area | Files / components | Change | Compatibility notes |
|------|--------------------|--------|---------------------|
| API | `...` | ... | ... |
| Data | `...` | ... | ... |
| UI | `...` | ... | ... |
| Tests | `...` | ... | ... |

## Design

Recommended approach: ...

| Option | Pros | Cons | Reversibility |
|--------|------|------|---------------|
| A (recommended) | ... | ... | ... |
| B | ... | ... | ... |

Would choose differently if: ...

## Steps

### 1. <goal>

- Files: `existing/path` (modify), `new/path` (new)
- Change: ...
- Verification: <test to add>; run `...`
- Done when: ...

### 2. <goal>

- Files: ...
- Change: ...
- Verification: ...
- Done when: ...
- Depends on: 1

## Rollout and rollback

- Feature flag: `<name>`, default off, remove after ...
- Migration: expand / backfill / contract; rollback impact: ...
- Signals to watch: ...
- Rollback: ...

## Stop and confirm before

- [ ] ...

## Open questions

1. ... (recommended default: ...)

## Follow-ups (out of scope)

- ...
