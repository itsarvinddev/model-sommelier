# Claude models

Checked 2027-01-01 against [model selection](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model), [effort](https://platform.claude.com/docs/en/build-with-claude/effort) and [Claude Code model configuration](https://code.claude.com/docs/en/model-config). Verify backend, availability, data rules and alias resolution locally.

## Starting points

| Task | Public Claude API example | Starting effort |
| --- | --- | --- |
| Light, scoped extraction, classification and routing | Haiku 5.5, `claude-haiku-5-5` | `low` for short unambiguous work, `medium` for search and tools |
| Standard, bounded engineering, reviews and artifacts | Sonnet 5.6, `claude-sonnet-5-6` | `medium`, then `high` if coverage is weak |
| Strong, unclear substantial tasks, difficult debugging, complex workbooks, computer use or visual loops | Opus 5.6, `claude-opus-5-6` | `medium`, then `high` |
| Frontier, deep research, difficult migrations or sustained reasoning | Fable 5.2, `claude-fable-5-2` | `high` for hard long tasks, `medium` where measured quality holds |

Supported levels on these public models run from `low` through `medium`, `high`, `xhigh` and `max`. Compare a more capable model at moderate effort before investing heavily in a smaller one. Beyond `high` seek measured benefit. For long assignments state the finished condition. A list of unfinished steps is a partial handoff.

Claude Code defaults these versions to `medium` absent overrides. The Messages API defaults Fable to `high`. Retest effort after upgrades. For a fresh, latency-sensitive chat consider Sonnet at low or medium. Answer an existing quick question directly.

## Claude Code

Use the [Agent tool](https://code.claude.com/docs/en/sub-agents) as exposed. A per-call `model` normally takes `haiku`, `sonnet`, `opus` or `fable`. Full IDs or `inherit` belong in a verified agent definition. An invocation alias can override that definition. Omit it for a deliberate exact pin. If an alias cannot ensure a required version, say so before dispatch. A broker with an exact-ID target uses its own schema.

| Optional profile | Default | Access |
| --- | --- | --- |
| `economy-reader` | Haiku medium | Read, Grep, Glob and LSP. Pass project constraints because ordinary CLAUDE.md startup loading is omitted. |
| `economy-analyst` | Sonnet medium | Same local read tools, no web, tests or edits |
| `economy-worker` | Sonnet medium unless overridden | Inherited tools except Agent and SendMessage, including available domain skills |

For an open assignment pass a supported `subagent_type`, alias, `effort` and brief. If profiles are absent use a compatible built-in role with explicit controls where possible. Inspect Explore's actual model before counting savings. A prompt alone cannot enforce a tool allowlist. Check `/tasks` for worker settings and `/effort status` for the lead. Reserve `/model` or `/effort` changes for the user.

The Claude Agent SDK exposes the definitions and controls chosen by its application. Do not assume CLI commands, profiles or per-call overrides exist. In Claude Code a review command's own effort can change the findings threshold. Cloud or premium review and `opusplan` have separate behavior. Avoid enabling them as a routing shortcut.

## Usage limits

Fable can draw on usage credits, including noninteractive requests without a prompt. Without authorization use a capable allowed choice such as Opus for open work, or resolve a blocked pin. An inherited advisor can add full-transcript reads at another rate. Haiku 5.5's price changes above 100K total prompt tokens, cached input included. Use bounded reads and compare total outcomes with Sonnet for large repeated requests.

For forced settings, resumption, access failures or cost spikes see [runtime diagnosis](claude-code-runtime.md). For applications constructing Messages requests see [direct API migration](claude-api-routing.md).
