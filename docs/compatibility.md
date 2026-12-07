# Compatibility

Every skill uses only the portable [Agent Skills](https://agentskills.io/specification) fields (`name`, `description`) and plain Markdown, so the same files work in every agent below. Platform-specific behavior (invocation control, tool restrictions, UI metadata) is intentionally **not** added to `SKILL.md`; configure it in your own install if you need it.

**Status of this matrix.** Discovery paths and features were verified against each vendor's official documentation on **2026-12-07** (sources below). Skill behavior has been evaluated only where [evaluation results](evaluation.md#recorded-results) say so. A row here means "the format is supported", not "every skill was tested on that agent".

## Discovery matrix

| Agent | Project skills directory | User skills directory | Install options from this repo | Notes |
| --- | --- | --- | --- | --- |
| Claude Code | `.claude/skills/` (nested `.claude/skills/` in subdirectories also discovered) | `~/.claude/skills/` | Plugin marketplace (per-category plugins), `npx skills`, `scripts/install.py`, manual copy | Plugin skills are namespaced (`/skill-specs-core:debugging`). `description` + `when_to_use` truncated at 1,536 chars in the listing. Does not list AGENTS.md as supported; the repository [AGENTS.md](../AGENTS.md) is for agents working *on* this repo. |
| OpenAI Codex | `.agents/skills/` in the working directory and each parent up to the repo root | `~/.agents/skills/` (admin: `/etc/codex/skills`) | `npx skills`, `scripts/install.py`, manual copy | Optional `agents/openai.yaml` adds UI metadata and invocation policy; not shipped here. Initial skill list budget is ~2% of context / 8,000 chars, so install only the categories you need. |
| Gemini CLI | `.gemini/skills/` or `.agents/skills/` | `~/.gemini/skills/` or `~/.agents/skills/` | `gemini skills install`, `npx skills`, `scripts/install.py`, manual copy | `.agents` wins over `.gemini` within a tier. Manage with `/skills list|enable|disable|reload`. |
| Cursor | `.cursor/skills/`, `.agents/skills/` (also reads `.claude/skills/`, `.codex/skills/`) | `~/.cursor/skills/`, `~/.agents/skills/` | `npx skills`, `scripts/install.py`, manual copy | Cursor's docs URLs currently redirect to `docs.grok.com` ("Grok Build Agents Window"); paths were read there. Rules (`.cursor/rules/*.mdc`) are a separate mechanism. |
| GitHub Copilot | `.github/skills/`, `.agents/skills/`, `.claude/skills/` | `~/.copilot/skills/`, `~/.agents/skills/` | `npx skills`, `scripts/install.py`, manual copy | Supported surfaces: Copilot CLI, cloud agent, code review, agent mode in VS Code / Visual Studio / JetBrains; "supported locations depend on the surface". |
| Other spec-compliant agents | Usually `.agents/skills/` | Usually `~/.agents/skills/` | `npx skills` (targets ~79 agents), manual copy | Check the agent's docs. |

**Portable default:** `.agents/skills/` (project) or `~/.agents/skills/` (user) is read by Codex, Gemini CLI, Cursor, and Copilot. Claude Code needs `.claude/skills/` or the plugin marketplace.

## Feature support relevant to these skills

| Capability | Used by this repo? | Notes |
| --- | --- | --- |
| `name` / `description` frontmatter | Yes, required | Universal. |
| `references/`, `assets/` loaded on demand | Yes, in a few skills | All agents above read files the skill links to; loading depends on the agent following the link. |
| `scripts/` | Not currently | Would require the agent to have shell access. |
| `allowed-tools` | No | Experimental in the spec; support varies. |
| Claude Code extensions (`disable-model-invocation`, `context: fork`, `paths`, …) | No | Ignored by other agents; would fragment behavior. |
| Codex `agents/openai.yaml` | No | Optional UI/policy metadata. |

## Category nesting

The repository stores skills at `skills/<category>/<skill>/`. Agents discover skills one directory below their skills root, so **install the skill directory itself** (for example `.agents/skills/debugging/SKILL.md`), never the category directory. The Claude Code marketplace (explicit paths, checked with `claude plugin validate`) and `scripts/install.py` (tested) handle this. `npx skills` documents three-level discovery; that was not executed during this revamp. The spec does not define category nesting.

## Sources (read 2026-12-07)

- Agent Skills specification — <https://agentskills.io/specification>
- Claude Code skills — <https://code.claude.com/docs/en/skills>; marketplaces — <https://code.claude.com/docs/en/plugin-marketplaces>, <https://code.claude.com/docs/en/plugins/marketplace-reference.md>, <https://code.claude.com/docs/en/plugins/manifest-reference.md>
- OpenAI Codex skills — <https://learn.chatgpt.com/docs/build-skills> (redirected from the former developers.openai.com Codex skills page)
- Gemini CLI skills — <https://geminicli.com/docs/cli/skills/>
- Cursor skills and rules — <https://docs.grok.com/build/agents-window/skills>, <https://docs.grok.com/build/agents-window/rules>
- GitHub Copilot agent skills — <https://docs.github.com/en/copilot/concepts/agents/about-agent-skills>; custom instructions — <https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>
- `skills` CLI — <https://github.com/vercel-labs/skills>
- AGENTS.md — <https://agents.md/>
