# Claude models

Read when the session can start Claude workers: Claude Code, the Claude Agent SDK, or a delegation tool that lists a Claude provider. Model facts checked 2026-11-28; recheck after a model or product release instead of browsing for every task.

## Tier map

| Tier | Model (alias) | Start | Next step |
| --- | --- | --- | --- |
| `light` | Haiku 5.5 (`haiku`) | `medium`; `low` for short unambiguous extraction | Sonnet `medium` |
| `standard` | Sonnet 5.5 (`sonnet`) | `medium`; `high` for harder or longer analysis and polished artifacts | Opus `medium` |
| `strong` | Opus 5.5 (`opus`) | `medium` | `high`, then Fable `medium` |
| `frontier` | Fable 5.2 (`fable`) | `medium` | `high` |

- Unclear substantial work: Opus `medium`.
- A fresh latency-sensitive chat session: suggest Sonnet `low` or `medium` (Haiku for simple chat at volume). Answer a current one-shot question directly.
- Computer use and vision-heavy loops: Opus `medium`.
- Effort names: `low`, `medium`, `high`, `xhigh`, `max`. Claude Code's default is `medium` on all four models; API defaults differ (see [claude-api-routing.md](claude-api-routing.md)). Before a model exceeds `high`, compare the next model at `medium` or `high`. Reserve `xhigh` and `max` for explicit preferences or demonstrated benefit.
- Raising effort helps when the model needs to think longer, call more tools or check its work more. It does not supply knowledge or skill the model lacks; that needs the next model.
- Fable at `low` or `medium` sometimes ends a long multistep turn early by listing what remains. Give a Fable worker an explicit finished state, and treat a hand-back that lists remaining work as partial.

Do not default to `opusplan`: it puts code edits on Sonnet, so measure it on the user's tasks before recommending it.

## Controls in Claude Code

Invoke the Agent tool with the profile, an explicit model alias (`haiku`, `sonnet`, `opus`, `fable`), an explicit `effort`, and the assignment. For example, scoped implementation uses `subagent_type: economy-worker`, `model: sonnet`, `effort: medium`. Full model IDs belong in verified agent definitions, not in Agent's `model` parameter. When a definition intentionally pins a full model ID, omit the per-call alias so it does not override that pin. Profile fields such as `omitClaudeMd` and `autoCompactWindow` are not invocation parameters.

| Profile | Pins | Tools |
| --- | --- | --- |
| `economy-reader` | Haiku `medium`, starts without ordinary CLAUDE.md files | Read, Grep, Glob, LSP |
| `economy-analyst` | Sonnet `medium` | Read, Grep, Glob, LSP |
| `economy-worker` | Sonnet `medium` unless the call sets model and effort | Everything except Agent and SendMessage |

The reader and analyst are read-only by their tool allowlist: they cannot edit, run commands or fetch the web. If the profiles are missing, a suitable built-in agent with explicit controls is the fallback. Built-in Explore follows the main model, so pass `model: haiku` instead of assuming it is cheap. A prompt-only tool restriction is weaker than a registered reader allowlist. If `effort` is not accepted, omit it and say so once. Inspect `/tasks` for a worker's effective settings and `/effort status` for the lead.

Recommend `/model` or `/effort` at a natural boundary when a main-session change would help; these recommendations do not switch the running session.

In an application built on the Claude Agent SDK the tier map and effort names are the same, but the controls are the ones the application defines: its agent definitions set each subagent's model, and the slash commands and built-in agents above may not exist. Work from the delegation tool the application exposes.

Review commands such as `/code-review` take their own effort level, which sets how many lower-confidence findings are reported. Choose it by the risk of the change. Cloud or `ultra` review can be billed separately, so leave starting it to the user.

## Billing boundaries

Fable can require usage credits, and noninteractive requests can bill without a consent prompt. Use it only within already authorized access and billing; otherwise use Opus and disclose any material capability limit. Do not enable fast mode, credits, teams, advisors, or workflows as a side effect of reducing usage. An inherited advisor reads the whole transcript at the advisor's rate, so a Haiku worker with an advisor can cost more than Haiku alone.

Haiku 5.5's prompt price tier rises above 100K total prompt tokens, cached tokens included. For large recurring prompts or correction-heavy work, compare Sonnet on completed-task quality and total observed usage.

For forced settings, access errors, resumption and usage diagnosis, read [claude-code-runtime.md](claude-code-runtime.md).
