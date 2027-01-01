# DeepSeek models

Checked 2027-01-01 using [models and pricing](https://api-docs.deepseek.com/quick_start/pricing/), [updates](https://api-docs.deepseek.com/updates/) and [thinking controls](https://api-docs.deepseek.com/guides/thinking_mode/). These starting points are this skill's recommendations. Check the actual endpoint and host before applying them.

## Choose by input and work

| Task | Starting candidate | Adjustment |
| --- | --- | --- |
| Explicit extraction or classification at volume | `deepseek-flash` at `low` when supported | Use deterministic processing for a fixed pattern. Try `high` if coverage suffers. |
| Everyday code, documents, tool use or visual work | `deepseek-flash` at `high` | Check actual input and tool support. Verify the resulting artifact or user path. |
| Difficult text reasoning, design trade-offs or multi-file diagnosis | Compare Flash and `deepseek-v4-pro` at `high` on representative work | Prefer demonstrated task quality. Reserve `max` for a justified, budgeted case. |

There is no assumed fourth model. The public API currently serves Flash as V4.1 Flash 1214 with vision. V4 Pro 0813 is text-only. **Never route a required screenshot to Pro as an upgrade.** For text-only deep analysis a separate verified extraction can be useful if the assignment allows it. Keep direct visual judgment on a vision-capable route.

The public names `deepseek-v4-flash` and `deepseek-v4-flash-vision-exp` currently route to the same newer Flash model and billing. Do not count them as independent reviewers. For an exact retired revision, disclose the redirect before proceeding. A gateway may pin a different backend. Check its evidence before asserting equivalence.

## Host controls

Use an already configured route. [Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/), [Claude Code](https://api-docs.deepseek.com/quick_start/agent_integrations/claude_code/) and [OpenCode](https://api-docs.deepseek.com/quick_start/agent_integrations/opencode/) can be wired to DeepSeek. Inspect the host's selectable IDs, aliases, profiles and options. Preserve gateway namespaces. A Claude alias or an OpenAI-compatible wire format does not identify the underlying vendor. This bundle has no separate DeepSeek installer.

Use the chosen host's control only if offered. Where it exposes just a preset or inheritance, report that limit. When implementing an application, use the [model listing](https://api-docs.deepseek.com/api/list-models/) for available input types, effort levels and per-protocol support. Missing metadata is unknown. A model listing grants no delegation rights. Do not change endpoints, keys, account settings or profile files for a routing request.

## Direct API only

Both public models default to thinking enabled at `high`. Native levels are `low`, `high` and `max`. Compatibility aliases map `minimal` to low, `medium` and `xhigh` to high, and `ultra` to max. Moving from medium to high on this API gives no extra depth. A request for a distinct intermediate level needs clarification if it cannot be represented.

| Interface | Use the matching request shape |
| --- | --- |
| OpenAI-compatible Chat Completions | `thinking.type` for `enabled` or `disabled` and `reasoning_effort` for the level |
| Responses | `reasoning.effort` with `none` to disable, or a supported level |
| Anthropic-compatible Messages | `thinking.type` and `output_config.effort` per the endpoint contract |

For Chat Completions with `tools`, retain provider-returned `reasoning_content` unchanged as opaque protocol state for all previous turns, even turns without a tool call. Without `tools` this field is unnecessary. Keep it out of user reports, logs and handoffs. Let managed clients handle their own state. Exercise request construction and tool-result pairing locally with synthetic fixtures.

Use current rates for the actual route, cache hits and misses, and output. A [rate limit](https://api-docs.deepseek.com/quick_start/rate_limit/) calls for bounded backoff or less concurrency. Do not turn an account limit into repeated model changes or assume another key provides separate capacity.
