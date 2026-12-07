# Migration Guide: 1.x → 2.0

## Skill changes

| 1.x | 2.0 | Action |
| --- | --- | --- |
| `indexing` (`skills/database/indexing`) | Merged into `query-performance` | Remove your installed `indexing` skill and install `query-performance`. All indexing guidance is in its "Index decisions" section. |
| `seo` at `skills/core/seo` | `skills/frontend/seo` | Path change only; the skill name is unchanged. Update any path-based scripts or symlinks. |
| `anti-ai-slop` at `skills/frontend/anti-ai-slop` | `skills/design/anti-ai-slop` | Path change only. |
| — | 15 new skills | Optional; see the [catalog](skill-catalog.md). |
| All other skills | Same name and path | Descriptions now include `Not for … (use x)` boundaries; content otherwise improved in place. |

Installed copies use the skill name as the directory, so only `indexing` users must act.

```bash
# scripts/install.py users
python3 scripts/install.py --dest <dir> --remove indexing
python3 scripts/install.py --dest <dir> --skill query-performance

# manual installs
rm -rf .agents/skills/indexing   # inspect first if you customized it
```

## Repository format changes (contributors)

| 1.x | 2.0 |
| --- | --- |
| Skill directory must contain only `SKILL.md` | `references/`, `assets/`, `scripts/` allowed when linked from `SKILL.md` |
| `specs/skill-specification.md`, `specs/skill-authoring-standard.md`, `specs/naming-conventions.md`, `specs/quality-standard.md`, `docs/creating-a-skill.md` | Consolidated into [`docs/skill-authoring-guide.md`](skill-authoring-guide.md) |
| `docs/getting-started.md`, `docs/contributing.md` | Folded into [README](../README.md) and [CONTRIBUTING](../CONTRIBUTING.md) |
| `examples/custom-skill/SKILL.md` | Removed; use [`templates/skill/SKILL.md`](../templates/skill/SKILL.md) and any real skill as an example |
| Template `**Status:** Draft` marker | Removed |
| Bash validator | Python validator (`scripts/validate_skills.py`); `bash scripts/validate-skills.sh` still works |
| No evals | `tests/evals/<skill>.json` required for every skill |
| No install path | Marketplace, `npx skills`, `scripts/install.py`; see [installation](installation.md) |
