# Gemini models

Checked 2027-01-01 against [Google's selection guide](https://aistudio.google.com/docs/choosing-a-model), [thinking levels](https://aistudio.google.com/docs/thinking) and the runtime guides below. API IDs, Antigravity tiers and Gemini CLI aliases are different selectors. Use whichever the current host exposes.

## Choose a starting point

| Work | Public API candidate | Thinking level |
| --- | --- | --- |
| Light extraction, tagging and bulk summaries | Gemini 3.5 Flash-Lite, `gemini-3.5-flash-lite` | `minimal` by default, then `low`, `medium` or `high` |
| Standard, everyday coding, fast parallel readers, computer use, mixed documents or video | Gemini Helium, `gemini-helium` | `medium` for interactive work, `high` default. Also supports `minimal`, `low` and `xhigh`. |
| Strong, repository-wide diagnosis, interactive refactoring and dense analysis | Gemini Neon, `gemini-4-neon` | `medium` when interactive, `high` default. Also supports `low` and `xhigh`. |
| Frontier, deep verification, demanding research or long asynchronous work | Gemini Carbon, `gemini-4-carbon` | `medium` default, `low` or `high`. No `xhigh`. |

For substantial work of unclear difficulty consider Neon at `medium`. Tune thinking first when steps were skipped. If Neon `high` stalls, compare `xhigh` with Carbon `medium` against the actual acceptance check. Never assume an API level is available on a worker. Neon and Carbon require paid API access. Check plan, latency and authorization before using them.

Hydrogen (`gemini-4-hydrogen`) may still be an available everyday model. Honor a pin and its actual controls. Check [deprecations](https://aistudio.google.com/docs/deprecations) before recommending old IDs. Existing public API projects calling `gemini-4-argon` now route to Carbon. New projects cannot select Argon. Disclose model and billing changes before relying on an exact-version request.

## Antigravity app and CLI

Use the current [subagent](https://antigravity.google/docs/subagents/) schema. Versions exposing `invoke_subagent` take a fresh brief in `Prompt` and may offer `TypeName`, `Role`, `Workspace` and `Model`. Use its workspace options for isolation. Inspect the live `Model` enum: some versions expose only **tiers** (`inherit`, `flash`, `pro`, and optionally `flash_lite`), while others also list explicit model/effort labels for explicit user requests. No tier name guarantees a particular public model, and a tier-only interface may have no per-worker thinking control.

- A file's `model`, even `inherit`, has overridden the call's `Model` in tested versions. Bundled `economy-reader` pins `flash_lite` and `economy-analyst` pins `flash`. Use these only if those tiers work here. `economy-worker` leaves the selection open. Use a compatible built-in such as `research` for reading or `self` for writing when needed.
- Inheritance follows the invoking executor. Orchestrator can pair a planner and executor, so check which model actually ran. Keep the user's Orchestrator selection. Inspect the agent card or reported model when exposed. Avoid inferring settings from an alias or relying on `agy agents` to list subagent-only profiles.
- Reader and analyst need `run_command` for searches. It can write. Specify read-only scope and inspect consequential changes. For enforced read-only work verify the selected built-in's sandbox. Validate actual tools against this runtime. A loader may accept an unknown tool name that the worker cannot use. With an explicit request to customize an agent, confirm the intended profile and validate the tool against this installation. Earlier Antigravity versions used `search_web` and could hang on an invalid name. For an authorized web-enabled reader, change only that profile and align any conflicting local-only instructions. Keep read-only and data limits intact.
- [CLI effort](https://antigravity.google/docs/cli/commands/effort) can persist across sessions. Recommend `/effort` instead of running it. A supported `--effort` flag scopes a new CLI invocation. Do not start another CLI to route work. Do not turn on `/boost`, `/swarm`, `/teamwork` or workflows for savings.

## Gemini CLI

Check [subagents](https://geminicli.com/docs/core/subagents/) and trusted project settings. With `invoke_agent` the caller supplies a name and task. Some versions expose one tool per agent. If no per-call model or thinking level exists, select a compatible profile.

| Bundled profile | Behavior |
| --- | --- |
| `economy-reader` | `flash-lite` alias, local reading tools |
| `economy-analyst` | `flash` alias, local reading tools |
| `economy-worker` | Inherits, can perform scoped edits and checks |

Project profiles in `.gemini/agents/` may need trust and acknowledgement. User profiles live in `~/.gemini/agents/`. Use real files because some versions skip symlinks. The installer copies them. Keep the main Auto selection intact. A session model change affects inheriting agents, leaving pinned profiles unchanged. If an optional profile fails, report the failure once and use a permitted inheriting owner such as `generalist` or the lead. If the user required the failed pin, hold it for a decision.

For configuration see [generation settings](https://geminicli.com/docs/cli/generation-settings/) and [tools](https://geminicli.com/docs/reference/tools/). Check `agents.overrides.<name>.modelConfig.model` or an agent-scoped `modelConfigs.customOverrides` before proposing changes. Session statistics alone may not identify which worker used a model. Treat `max_turns` or `timeout_mins` cutoffs as partial.

## Direct API only

Use the endpoint's thinking field and preserve prior turns and opaque thought signatures as the SDK requires. For label-only decisions, evaluate [Gemini Decision](https://aistudio.google.com/docs/models/gemini-decision-2) separately from workers that must act. A [managed Antigravity agent](https://aistudio.google.com/docs/antigravity-agent) has its own `agent_config`. Do not transfer its model parameter to a local tier picker. Allow sufficient output during comparisons so truncation does not decide the winner.
