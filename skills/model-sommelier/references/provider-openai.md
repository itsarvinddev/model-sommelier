# OpenAI models (ChatGPT and Codex)

Read when the session can start OpenAI workers: Codex CLI, the Codex IDE extension, Codex or Work in the ChatGPT desktop app, or a delegation tool that lists an OpenAI or Codex provider. Model facts checked 2026-11-28 (review-precision and effort guidance rechecked 2026-12-09); recheck after a model or product release instead of browsing for every task.

## Tier map

| Tier | Model (identifier) | Start | Next step |
| --- | --- | --- | --- |
| `light` | GPT-6 Luna (`gpt-6-luna`) | `low` when the expected result is clear (extract fields, tag or classify supplied input); `high` when the worker must search or read across files | `xhigh` for a problem with clear constraints, then Sol `medium` |
| `standard` | GPT-6.2 Sol (`gpt-6.2-sol`) | `medium` | `high` |
| `strong` | GPT-6.2 Sol (`gpt-6.2-sol`) | `high` | `xhigh`, then Astra `low` or `medium` |
| `frontier` | GPT-6.2 Astra (`gpt-6.2-astra`) | `medium` | `high`; `xhigh` for open-ended problems that need trade-offs weighed and assumptions tested |

- Unclear substantial work: Sol `medium`. That is OpenAI's own starting point for most workflows; starting on Astra is the capability-first alternative and a spend decision for the user.
- GPT-6.1 Terra (`gpt-6.1-terra`) at `medium` is a cheaper `standard` option when the work is driven by screenshots, charts or computer use, and for focused fixes that are easy to verify. OpenAI's selection guide recommends it for interpreting visual information, yet its own strengths table ranks Astra and Sol above Terra for every kind of work, visual included. So start on Terra where a visual result is easy to check, and move to Sol when it falls short.
- Earlier generations a picker may still list (`gpt-6.1-sol`, `gpt-6-astra`) sit in the same tier as their successors and remain available (not deprecated). Use one only when the user or a roster names it—for example, if a user prefers `gpt-6.1-sol` as a quieter code-review alternative.
- Effort names in Codex configuration: `low`, `medium`, `high`, `xhigh`, `max`, `ultra`. Luna has no `ultra`. The app labels them Light, Medium, High, Extra High, Max and Ultra. The API has no `ultra` and adds `none` on Terra and Luna.
- OpenAI's ladder differs from the general rule in one place: it puts Luna `xhigh` below Terra and Sol `xhigh` below Astra `low`, so one step past `high` on the cheaper model is a documented option before the next tier. Compare both on the actual task and keep the lightest setting that meets the quality bar.
- Match effort to the depth of the investigation: a quick survey fits `medium`; tracing one suspected cause across several systems can need `high`; several interacting causes can need `xhigh`.
- `max` and `ultra` are for one unusually hard task or for ambitious work that splits cleanly. Most tasks need neither. Use them only on the user's explicit preference.

## Controls in Codex

Subagents are enabled by default (`agents.enabled`). Local Codex starts one after a direct request or an applicable `AGENTS.md` or skill instruction. This skill is such an instruction once it is loaded and the routing table calls for a worker; it is not a reason to delegate work the main session should do directly.

Model and effort for a subagent resolve in this order:

1. `model` and `model_reasoning_effort` in a custom agent file. A file's value wins over everything below.
2. The model or reasoning effort named explicitly when spawning.
3. `agents.default_subagent_model` and `agents.default_subagent_reasoning_effort` in `config.toml`.
4. The parent session's model and effort.

A spawn that names a model but no effort gets `agents.default_subagent_reasoning_effort` when that is configured, and the model's own default otherwise. An agent file that sets only `model` keeps whatever effort was resolved before the file applied, which can be the parent's. So name both the model and the effort whenever a worker should differ from the parent.

The spawn tool is `spawn_agent`. Its parameters are `task_name`, `message`, `agent_type` (a built-in or registered agent), `model`, `reasoning_effort` and `fork_turns`. Two rules decide whether a setting takes effect:

- `fork_turns` defaults to `"all"`, which copies the parent's whole history into the worker and makes it inherit the parent's model and effort. A full-history fork does not accept `model` or `reasoning_effort`. Set `fork_turns` to `"none"` on every spawn that sets either one.
- With `fork_turns: "none"` the worker starts with no parent history, so the `message` must carry the whole assignment. Prefer this for readers and analysts even when their agent file pins the model: copying a long parent history into a cheap worker spends the tokens the routing was meant to save.

For example, a harder analysis on a built-in agent: `agent_type: "explorer"`, `model: "gpt-6.2-sol"`, `reasoning_effort: "high"`, `fork_turns: "none"`. Check these names against the tool's schema in the running version, and do not invent a parameter.

| Agent | Pins | Use |
| --- | --- | --- |
| `economy-reader` (bundled) | `gpt-6-luna`, `high` | Finding files and extracting explicit facts |
| `economy-analyst` (bundled) | `gpt-6.2-sol`, `medium` | Bounded investigation and review |
| `economy-worker` (bundled) | Nothing: takes the spawn's model and effort | Scoped implementation, research or documents |
| `explorer`, `worker`, `default` (built in) | Nothing: inherit unless the spawn sets them | Fallback when the bundled profiles are not registered |

A registered agent's pins cannot be changed by a spawn, so use a built-in agent with explicit values when a reader or analyst needs a different setting, for example Luna at `low` for short extraction or Sol at `high` for a harder analysis.

Custom agents live in `~/.codex/agents/` (personal) or `.codex/agents/` (project) as TOML files. Subagents inherit the parent's sandbox and approval settings, and an agent file cannot replace them. An instruction not to edit files does not create a read-only sandbox, so a reader's read-only scope is a rule the worker follows; check the working tree afterwards when it matters. Codex agents also inherit the parent's tools and MCP servers, so the bundled reader and analyst can read the web when the parent can.

Codex waits for the requested agents and returns one consolidated response. To inspect what applied: the spawn tool's role list states each registered agent's pinned model and effort, and in the CLI `/subagents` opens a worker's thread. No command reports a worker's effective effort directly, so describe an unpinned worker's settings as requested, not observed. `/model` shows and changes the main session's model and effort (Max and Ultra sit under "More reasoning…"). Recommend a `/model` change at a natural boundary; do not claim a config edit changed a running session.

In the ChatGPT app without subagent tools, this skill reduces to a recommendation: name the model and effort for the user to select beneath the composer (open **Advanced** from the Power slider to pick a specific model).

## Billing boundaries

Subagent workflows use more tokens than a comparable single-agent run, and higher effort raises tokens and latency. Sol costs fewer credits per token than Astra. Ultra is available only to eligible accounts and, in ChatGPT Work, delegates to subagents on its own. Do not select Max, Ultra, or the priority service tier as a side effect of reducing usage, and use Astra only within access and spend the user has already authorized; otherwise use Sol and disclose any material capability limit.

## Briefing a GPT-6.2 worker

- Describe the task as you would to a colleague who knows the project, then say what you will look for when you review the result.
- Say what counts as finished and where the work must be exhaustive.
- For visual or interactive results, have the worker check the output at the size people will see it and try the actions it is meant to support.
- On a shared machine, tell each worker to limit how many builds or tests it runs at once, and to stop the background jobs and remove the temporary files it created.
- For code reviews—especially at `high` or `xhigh` effort—state the precision bar explicitly: require a concrete failure path under realistic inputs, skip style nits and hypothetical edge cases, cap findings, and allow a clean pass ("No actionable findings"). GPT-6.2 Sol and Astra can otherwise over-report speculative concerns; if reviews stay noisy, tighten the brief or step effort down (to `high` or `medium`) rather than escalating further, or suggest `gpt-6.1-sol` for the user to approve.

## Direct API use

Only when implementing an application that calls the OpenAI API. Let code choose the model when the task type already determines it. Start on Sol at `medium`, try the same model at two effort settings on representative inputs, and keep the lightest setting that meets the quality bar. Use Luna for small repeatable tasks and reserve Astra for demanding engineering or analysis. Revisit the settings when a new model ships. Use current pricing pages for any cost calculation; the dated figures are in [source-notes.md](source-notes.md).
