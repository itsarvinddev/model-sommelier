# Gemini models (Gemini CLI and Antigravity)

Read when the session can start Gemini workers: Antigravity (app, IDE or CLI), Gemini CLI, or a delegation tool that lists a Gemini or Antigravity provider. Model facts checked 2026-11-28; recheck after a model or product release instead of browsing for every task.

## Tier map

| Tier | Model (identifier) | Antigravity worker tier | Start | Next step |
| --- | --- | --- | --- | --- |
| `light` | Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) | `flash_lite` | `minimal` for bulk extraction; `low` otherwise | Hydrogen `medium` |
| `standard` | Gemini 4 Hydrogen (`gemini-4-hydrogen`) | `flash` | `medium` | `high` |
| `strong` | Gemini 4 Neon (`gemini-4-neon`) | `inherit` from a Neon session | `medium` | `high`, then `xhigh` or Carbon `medium` |
| `frontier` | Gemini 4 Carbon (`gemini-4-carbon`) | `inherit` from a Carbon session | `medium` | `high`, which is its maximum |

- The identifiers are the Gemini API's. Antigravity workers take a tier name instead (third column), and Antigravity resolves each tier to a model on its side; its documentation does not publish that mapping. On one account in November 2026, `flash_lite` ran Flash-Lite, `flash` ran Hydrogen at `high` and `pro` ran Hydrogen at `xhigh`, so `pro` is a step above `flash` and not a route to Neon. The only way to put a worker on Neon or Carbon there is `inherit` from a session on that model. Flash-Lite is not in Antigravity's model picker and is reachable only as the `flash_lite` worker tier.
- Unclear substantial work: Neon `medium`. When the work looks routine, Hydrogen `high` is Google's general starting point.
- Google's guidance by task: Hydrogen for routine code edits, document pipelines and parallel worker subagents; Neon for multi-file refactoring, repository-wide debugging and analysis someone is waiting on; Carbon for multi-hour background runs, deep research, formal proofs and security audits.
- Thinking levels: `minimal`, `low`, `medium`, `high`, `xhigh`. `minimal` exists only on Flash-Lite. `xhigh` exists only on Neon and Hydrogen. Carbon stops at `high`.
- The setting is `thinking_level` in the API, `/effort` or `--effort` in Antigravity CLI (`low`, `medium`, `high`, `xhigh`, and `max` on a model that offers it; the app labels `xhigh` Extra), and whatever option name a delegation tool lists for the model. Use the name the tool actually shows.
- Google's rule: tune the thinking level before switching models, and pick the lowest level that passes the quality bar. Keep `xhigh` for hard multistep problems where `high` falls short, because it raises latency and token use. Move to Carbon when Neon at `high` or `xhigh` gets stuck. When both Neon `xhigh` and Carbon `medium` are open, prefer Carbon if the failed attempt showed a missing capability and `xhigh` if it showed too little persistence.
- Gemini 4 Argon is an efficient reasoning model that some pickers list, and it is being retired from Antigravity. Use it only when the user or a roster names it.
- Deprecated identifiers can be served by a different model without an error, so confirm a model against the runtime's current list before pinning it.

## Controls in Antigravity

The main agent starts a worker with the `invoke_subagent` tool, which opens a separate session with no parent history. Its parameters are `TypeName` (the agent to run), `Role`, `Prompt`, `Model` and `Workspace` (`inherit`, `branch` for an isolated worktree, or `share`).

`Model` sets the worker's tier for that one call: `inherit` (default), `flash_lite`, `flash` or `pro`. It takes a tier name, never a model identifier, and there is no per-call or per-agent thinking level. An agent file's `model` field wins over the call: when the file sets one, even `inherit`, the call's `Model` is silently ignored. A worker on `inherit` runs on the model and effort of the agent that invoked it. In an Orchestrator session that is the executor, usually Hydrogen, not the planner. For the other tiers Antigravity chooses the variant. Check these names against the tool's schema in the running version.

Built-in subagents include `research`, `browser` and `self`. Custom agents are Markdown files with YAML frontmatter in `.agents/agents/<name>.md` (workspace) or `~/.gemini/config/agents/<name>.md` (global). A file's `model` field takes the same four tier names.

| Agent | Tier in its file | Use |
| --- | --- | --- |
| `economy-reader` (bundled) | `flash_lite`, fixed | Finding files and extracting explicit facts |
| `economy-analyst` (bundled) | `flash`, fixed | Bounded investigation and review |
| `economy-worker` (bundled) | None, so the call's `Model` applies and defaults to `inherit` | Scoped implementation, research or documents |
| `research` (built in) | Pass `Model` on the call | Reading and search in a read-only sandbox; also the fallback when the bundled profiles are not registered |
| `self` (built in) | Pass `Model` on the call | Fallback for work that writes |

- The bundled reader and analyst are read-only by instruction, not by their tools. In Antigravity `run_command` is the only tool that can list directories, find files or search contents (`read_file` reads one file and fails on a directory), so both profiles carry it and are told to use it for reading (the analyst may also run a check the assignment names). Put the read-only scope in the assignment and check the working tree afterwards where a stray write would matter. When the limit must be enforced, use the built-in `research` agent with `Model: "flash_lite"` or `"flash"`.
- To see what a worker actually ran on, read the `model` value in the subagent's transcript. It names the resolved model, with the effort as a suffix where there is one (for example `gemini-4-neon-medium`); a Flash-Lite worker records no effort. `agy agents` lists only agents that can act as the main agent, so the bundled profiles do not appear there even when they are loaded.
- The validator does not check the names in an agent's `tools` list, and a name the runtime does not know is dropped without an error or, in some versions, hangs the subagent. The current names are `read_file`, `edit_file`, `write_file`, `run_command`, `manage_task` and `search_web`. An agent file with no `tools` gets a small default set that cannot list, search, edit or run anything. Check a name against the running version before adding it to a profile.
- Antigravity allows subagents to start subagents. This skill still uses one delegation layer.
- Orchestrator is a planner and executor pair with its own model and effort settings, and `/effort` does not apply to it. Treat Orchestrator as the user's chosen main model: keep it, and delegate only where the routing table calls for a separate worker.
- `/effort` changes the session's level and saves it as the default for later sessions, so recommend it to the user instead of running it. `agy --effort <level>` applies to one run only. `agy models` lists the identifiers available to the account, with the effort as a suffix such as `gemini-4-neon-high`.
- `/boost`, `/swarm`, `/teamwork` and `/run-workflow` start multi-agent pipelines, and `/boost` and `/teamwork` need a paid plan. Do not start them as a side effect of reducing usage.

## Controls in Gemini CLI

Subagents are enabled by default. The main agent starts one through the `invoke_agent` tool, which takes the agent's name and a prompt (older versions exposed each agent as its own tool); it picks an agent by its description, and `@name` at the start of a prompt nudges it. Built-in agents are `codebase_investigator`, `cli_help` and `generalist`, plus `browser_agent`, which is off by default. Custom agents are Markdown files with YAML frontmatter in `.gemini/agents/` (project, loaded only in a trusted folder and after the user acknowledges each agent) or `~/.gemini/agents/` (user). Gemini CLI skips an agent file that is a symbolic link, so profiles there must be real files; `scripts/register.py` copies them for this runtime.

There is no per-call model or thinking parameter. A worker's model comes from its file's `model` field, which defaults to `inherit`, so the profile is the control.

| Agent | Pins | Use |
| --- | --- | --- |
| `economy-reader` (bundled) | `flash-lite` alias, read-only tools | Finding files and extracting explicit facts |
| `economy-analyst` (bundled) | `flash` alias, read-only tools | Bounded investigation and review |
| `economy-worker` (bundled) | Inherits the session model, all tools | Scoped implementation, research or documents |
| `codebase_investigator`, `generalist` (built in) | `codebase_investigator` pins its own model; `generalist` inherits | Fallback when the bundled profiles are not registered |

- Gemini CLI's own model list had no Gemini 4 identifiers when checked. There, read the tier map by family: Flash-Lite for `light`, Flash for `standard`, Pro for `strong`. Its aliases `flash-lite`, `flash` and `pro` resolve to the newest model of each family the account can use, which is why the bundled profiles pin aliases. The reader and analyst there are read-only by their tool lists.
- `/model` and `--model` change the model of every worker that inherits, and leave a worker that pins a model unchanged. Keep the user's Auto choice for the main session; it already picks a model by task complexity.
- If the account cannot use a pinned model, the immediate fallback is a worker that inherits (`economy-worker`, `generalist`) or the main session. Then propose changing the profile's `model` or adding a `settings.json` entry under `agents.overrides.<name>.modelConfig.model`. A thinking setting for one agent goes under `modelConfigs.customOverrides` with `overrideScope` set to the agent's name; `modelConfigs.overrides` works too but replaces Gemini CLI's built-in overrides instead of adding to them. These values pass to the API with little validation and a wrong one fails at run time, so propose the edit to the user instead of making it unasked.
- Gemini CLI has no view of one worker's effective settings. Its session statistics list the models the session called, which shows whether a pinned worker's model was used. Describe anything finer as requested, not observed.
- Subagents cannot call other subagents. Each has a turn limit (`max_turns`, default 30) and a time limit (`timeout_mins`, default 10); a worker stopped by either has returned partial work.

## Billing boundaries

Carbon and Neon are paid-tier models in the API and are missing from some Antigravity plans; Hydrogen and Flash-Lite are available more widely. Availability is not spending authorization: use Carbon only within access and spend the user has already authorized, otherwise use Neon and disclose any material capability limit. Subagents run in their own context window, which saves main-context tokens but still draws on the same account.

## Direct API use

Only when implementing an application that calls the Gemini API. Carbon, Neon and Hydrogen share a request schema, context window and tools, so a step can be routed to the model that fits it: a larger model designs or diagnoses, then Hydrogen writes the edits and iterates on tests. When switching models mid-conversation, return earlier model turns and thought signatures unchanged. When code needs only a label, a yes or no, or a score, consider `gemini-decision-1`. Batch and flex inference cost less for work that is not urgent. Run evaluations with an output limit high enough that it does not cut answers short. Use current pricing pages for any cost calculation; the dated figures are in [source-notes.md](source-notes.md).
