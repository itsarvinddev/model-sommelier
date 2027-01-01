# OpenAI models

Checked 2027-01-01 against [model selection](https://developers.openai.com/api/docs/guides/model-selection), [Codex models](https://learn.chatgpt.com/docs/models) and [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents). Confirm the live picker, provider and worker schema. A Codex host can also run other vendors.

## Choose a starting point

For a suitable Astra or Sol parent in Codex, start with the same model and effort for comparable work. Adjust a worker for a meaningfully different task. For a new choice, Sol at `medium` is the everyday baseline. Use measured quality and current plan costs.

| Work | Candidate | Effort |
| --- | --- | --- |
| Light, explicit extraction or tagging | GPT-6 Luna, `gpt-6-luna` | `low` for supplied, clear inputs. For an explicit Codex scanning subagent start at `high`, especially across files. |
| Standard, focused screenshots, charts or computer use | GPT-6.1 Terra, `gpt-6.1-terra` | `medium` with a visual check. Use Sol if broader reasoning is needed. |
| Standard to strong, implementation, reviews and tool loops | GPT-6.2 Sol, `gpt-6.2-sol` | Start `medium`, raise to `high` for deeper investigation. Compare `xhigh` with Astra for harder work. |
| Strong to frontier, cross-service debugging, demanding research, building and testing a complete app from a mockup | GPT-6.3 Astra, `gpt-6.3-astra` | `low` for clear briefs needing a polished output, `medium` for complex work, higher for conflicting hypotheses when justified. |

A single screenshot interpretation and a full app built from a screenshot need different checks. Inspect actual size, states and interactions for the latter. For noisy reviews ask for a few concrete defects with evidence, an impact and a realistic failure path. Accept zero findings. Try `medium` or `high` on routine reviews before escalating. An older version in the picker is a separate choice, never an implicit replacement.

## Codex workers

Inspect the actual spawn schema and model listing (`list_agent_models` where available). Only delegate and override settings where permitted. The role selector, available levels and support for fresh context vary by host.

- Where `spawn_agent` supports `fork_turns`, `"all"` copies the history and inherits the parent's settings. Do not pass `model` or `reasoning_effort` with that fork. To change either, use `fork_turns: "none"` and supply the complete assignment in `message`. A fresh reader can also avoid copying a long transcript.
- Select a registered profile or built-in role only if the tool exposes that control. Never send an invented `agent_type`. A generic child with an explicit brief can cover a missing role when its permissions suffice.
- For each setting, custom TOML pins win over explicit spawn values, then `[agents]` defaults, then parent values. A model chosen at spawn or by an agents default with neither effort set uses that model's default. A file that pins **only** the model keeps the previously resolved effort. For a distinct route, set both values on an unpinned role where supported.
- Bundled `economy-reader` pins Luna `high`, `economy-analyst` pins Sol `medium`, and `economy-worker` pins neither. To request Sol `high` use a compatible unpinned role, not the pinned analyst. Files in `.codex/agents/` or `~/.codex/agents/` can shadow built-ins. Check what this session loads.
- Children inherit the parent's sandbox, approval context, provider and MCP configuration. Features can be disabled. Read-only wording alone cannot prevent writes. Limit the assignment, select the right tools and check the diff where relevant. A clean listing proves that a profile exists, not that it ran as requested.

Use `/subagents` when available to inspect the worker. Report effective effort only with evidence. Recommend `/model` in the CLI for a lead change. In desktop Codex use the control below the composer and **Advanced** if the Power slider is shown. In ChatGPT use the model control in the message box. Without delegation tools give a recommendation only.

## Modes and direct API use

Higher effort and additional agents can consume more tokens. Stay within the authorized plan. Codex Ultra can start parallel agents. Persistent supports extended work on Astra. Neither is an automatic next step above `high`. Reserve Max, Ultra, Persistent, fast and priority modes for deliberate, authorized choices. Keep existing user settings intact.

For applications, check each [model's supported endpoints](https://developers.openai.com/api/docs/models) and use the endpoint's own fields. [Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) uses fixed `reasoning.effort` from `low` through `max` or [persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning) in Responses. Persistent currently needs the hosted clock and a supported deadline with fixed effort omitted. Never send a host's `ultra` or `persistent` label as a fixed API effort. Sol rejects `none`. For Luna with tools and reasoning, use Responses. Its Chat Completions function calling requires `none`.

Use application code for deterministic routing. Compare two supported settings on the same inputs and account for worker, tool and retry usage. Recheck routing after a model change.
