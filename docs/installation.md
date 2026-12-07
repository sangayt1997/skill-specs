# Installation

Install only the skills or categories you need: every installed skill's description is loaded into the agent's context at startup.

Pick one method. Review third-party installers before running them, and pin their versions in automation.

## Claude Code — plugin marketplace

The repository is a Claude Code marketplace with one plugin per category (`skill-specs-core`, `skill-specs-frontend`, …; see [skill catalog](skill-catalog.md)).

```text
# Claude Code 2.1.275 or later: one step
/plugin install skill-specs-core --marketplace sangayt1997/skill-specs

# Earlier versions
/plugin marketplace add sangayt1997/skill-specs
/plugin install skill-specs-core@skill-specs
```

The one-step syntax was taken from the `claude plugin validate` advice, which was checked on 2026-12-07.

Update with `/plugin marketplace update skill-specs`; remove with `/plugin uninstall <plugin>@skill-specs`. Plugin skills are namespaced, for example `/skill-specs-core:debugging`.

## Any agent — `npx skills`

The [`skills` CLI](https://github.com/vercel-labs/skills) documents discovery of the nested `skills/<category>/<skill>/` layout (per its README; not executed during the 2.0 revamp) and targets Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, and many others.

```bash
npx skills add sangayt1997/skill-specs --list                          # see what is available
npx skills add sangayt1997/skill-specs --skill debugging --skill code-review
npx skills add sangayt1997/skill-specs --skill '*' --agent codex        # all skills, one agent
npx skills add sangayt1997/skill-specs --skill debugging -g             # user-level install
```

Caution: if another source already installed a skill with the same name, the CLI overwrites it. Use `--list` first, or `--rename`.

## Any agent — `scripts/install.py` (no Node required)

A standard-library Python installer that copies skills into any skills directory and **refuses to overwrite or remove a skill you have edited** unless you pass `--force`.

```bash
git clone https://github.com/sangayt1997/skill-specs.git
cd skill-specs
python3 scripts/install.py --list
python3 scripts/install.py --dest .agents/skills --category core --category quality   # project, portable
python3 scripts/install.py --dest ~/.claude/skills --skill debugging                   # Claude Code, user
python3 scripts/install.py --dest .agents/skills --all --dry-run                       # preview
git pull && python3 scripts/install.py --dest .agents/skills --update                  # update
python3 scripts/install.py --dest .agents/skills --remove debugging                    # remove
```

Hashes of installed skills are recorded in `<dest>/.skill-specs.json`.

## Gemini CLI — native installer

```bash
gemini skills install https://github.com/sangayt1997/skill-specs --path skills/core/debugging --scope user
```

Repeat per skill. (`--path` selects a subdirectory of the repository; verify behavior with your Gemini CLI version.)

## Manual

Copy or symlink a skill directory — not its category directory — into the agent's skills folder:

```bash
cp -R skills/core/debugging .agents/skills/debugging       # Codex, Gemini CLI, Cursor, Copilot
cp -R skills/core/debugging ~/.claude/skills/debugging     # Claude Code
```

See [compatibility](compatibility.md) for every agent's paths.

## Choosing scope

| Situation | Suggested categories |
| --- | --- |
| Any codebase | `core`, `quality` |
| Web product | add `frontend`, `design`, `backend`, `database` |
| Services and platform work | add `architecture`, `backend`, `database`, `devops`, `security` |
| Mobile app | add `mobile`, `design` |
| LLM features or agent tooling | add `ai` |
| Starting new features | add `planning` |

## Renamed or removed skills

See the [migration guide](migration-guide.md) before updating from 1.x.
