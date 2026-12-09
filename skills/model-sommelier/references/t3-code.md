# Routing inside T3 Code

Read when the session runs in T3 Code: it has a `delegate_task` tool that starts a child on a named provider and model, and an `orchestrator_capabilities` tool that lists them. The tier maps stay in the provider files; this file says how T3 Code spells the controls and where its behaviour differs from each provider's own runtime. Checked 2026-12-01 against T3 Code 0.1.13. The session's own instructions about its tools win over this file.

## Which tool starts the worker

- A worker on the session's own provider, at settings the native subagent tool can express: use the native tool and the registered `economy-*` profile, as the provider file describes.
- A worker on another provider, or one that needs its own checkout: `delegate_task`. Moving work to another provider is still the user's choice (see SKILL.md), so this applies when they, a project rule or a roster ask for it.

## Controls on `delegate_task`

Call `orchestrator_capabilities` once and use the identifiers and option names it returns. The model goes in `target.model`, the effort in `target.options`.

| Provider in the listing | Tier models as listed | Effort option | Values seen |
| --- | --- | --- | --- |
| `claudeAgent` | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` | `effort` | `low`, `medium`, `high`, `xhigh`, `max`, `ultrathink` |
| `codex` | `gpt-6-luna`, `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6.2-astra` | `reasoningEffort` | `low`, `medium`, `high`, `xhigh`, `max`, `ultra` (no `ultra` on Luna) |
| `antigravity` | `gemini-4-hydrogen`, `gemini-4-neon`, `gemini-4-carbon` | `thought_level` | `low`, `medium`, `high`, and `xhigh` on some models |
| `opencode` | whatever the user has configured | `variant` | differs per model |

- **Always pass the effort.** The listing reports the options a child inherits from the session (`inheritedOptions`) and a default per model, and that default is not always the provider's own: the Codex models listed `low`. Which of the two an omitted option falls back to was not tested, so do not leave it out; either one can silently change the tier.
- The provider file's rule on levels above `high` covers `ultra` and `ultrathink` too. `fastMode`, `ultracode` and a `priority` service tier are paid or multi-agent modes: leave them off unless the user asks.
- Some listed models take no effort option at all (the Antigravity orchestrator models). Start them as they are and say so once.
- The listing is not a guarantee. A model it shows can still be refused when the child starts, and a model it omits may be found with the listing's search. Treat a refusal as a missing route and report it once.
- The `antigravity` provider can also list Claude models. A Claude model reached through Antigravity is a Claude model for tier, price and independence; only the harness around it differs.

## What each provider's child can see

T3 Code starts each provider's own agent, so a child sees what that agent loads on this machine. Observed with one probe per provider:

| Provider | Skills | `economy-*` profiles |
| --- | --- | --- |
| Claude | yes | yes, once registered for `claude-code` |
| Codex | yes | yes, once registered for `codex` |
| Antigravity | from `~/.gemini/config/skills`, not from `~/.agents/skills` | only when registered with `--runtime antigravity --t3-code` |
| OpenCode | yes, from `~/.claude/skills` and its own skills folder | none: this skill ships no OpenCode profiles |

T3 Code runs Antigravity with a private profile in place of `~/.gemini` (`GEMINI_HOME` points into `~/.t3/userdata/providers/antigravity/`). That profile links its skills folder to `~/.gemini/config/skills` and has its own `config/agents`, so skills in `~/.agents/skills` and profiles in `~/.gemini/config/agents` are not loaded there. [installing.md](installing.md) has the commands. The same isolation applies to global instruction files: do not assume any provider's child loads `~/.agents/AGENTS.md` (or another runtime's global rules). Keep project rules in the repository root and copy consequential constraints directly into the worker's assignment, as SKILL.md requires.

T3 Code documents these parts itself: [subagents and delegation](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md), [Antigravity](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md), [MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md) and [permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md).

A child that lacks the profiles still works from a complete assignment. Models reached only through OpenCode are outside this skill's tier maps: use one when the user or a roster names it, at the setting they give.

## Requested and observed

- A finished task reports `model` (requested) and `executedModel` (what ran). `executedModel` was filled in for Claude and Codex children and empty for Antigravity and OpenCode children.
- A provider that is out of usage fails the child with the provider's own message; one Antigravity child ended that way with "Individual quota reached". Report it once and continue on a route the user has allowed. Do not move the work to another provider on your own.
