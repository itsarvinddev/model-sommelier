# Direct Claude API routing

Read only when implementing or migrating an application that builds Claude requests itself. Claude Code and the Agent SDK manage native transcript details; do not add these fields to their Agent calls. Checked 2026-11-10. Confirm the deployed provider, model version, feature support, data policy, and current pricing before changing a production integration.

## A compatible request contract

When a task type already determines the route, select it in application code instead of paying a model to classify it. Keep routing policy separate from provider-specific request construction. Validate each supported model/provider pair; a family alias is not proof of access or feature parity.

- Keep conversation history append-only. Fable 5.2 validates the prefix preceding a thinking block on every account; edits to earlier messages, system instructions, or tools can fail, including MCP tool-list drift. If a deliberate rewrite is essential, use the documented opt-in to drop affected thinking and test the consequences. Never patch opaque reasoning or signatures.
- For an in-place model switch, retain unchanged history and let the server omit incompatible thinking. For a fresh session, send a factual handoff without old thinking blocks. Do not combine rewritten history with retained thinking. A successful response after switching does not prove prior reasoning was preserved. See [preserved thinking](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking).
- Use `tool_choice: {"type": "auto"}` for a shared contract. Sonnet 5.5, Opus 5.5, and Fable 5.2 reject forced `any`/`tool`. Use `strict: true` on eligible client tools and validate outcomes in application code: strict arguments do not force a tool call. Strict tools have schema/count limits, do not apply to MCP/computer/browser toolset entries, and are unavailable for Fable organizations using CMEK. Check the [Sonnet](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide) and [Fable](https://platform.claude.com/docs/en/models/fable-5-2/migration-guide) migration guides.
- Parse content by `type`, never assume the first block is text. Omit legacy sampling controls and assistant-prefill endings in shared requests; finish input on a user turn. Replace manual `budget_tokens` with supported effort. Verify token accounting after migrations, especially [Haiku 4.5 → 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide).
- Use `computer_toolset_20260801` on the Claude API and Google-managed Claude Models. Other providers differ; do not impose that spelling universally. Check the current [computer-use migration requirements](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide).

Preserve organization access and data-retention requirements. An unavailable tier is a routing constraint, not a reason to change retention, bypass an allowlist, or select restricted Mythos access. Treat safety fallback or refusal as an actual outcome and record the effective model when exposed.

## Thinking, effort, and output

Opus 5.5 and Fable 5.2 always use adaptive thinking. Sonnet 5.5's `between_tools` and Haiku 5.5's disabled thinking are supported only through `high`; use adaptive thinking above that. Neither reduced-thinking mode permits differing per-message effort. Default API effort is `high` for Sonnet/Fable and `medium` for Opus/Haiku; Claude Code's defaults differ. Prefer explicit supported settings.

Cache-preserving per-message effort requires supported models/providers and the documented beta mechanism. Changing top-level effort can rebuild the cache. Do not invent a universal per-turn control. `max_tokens` is an output ceiling including thinking, not a task spending cap: a cap that truncates useful work can increase retries. Handle stop reasons and incomplete work; request concise visible answers separately. See [effort](https://platform.claude.com/docs/en/build-with-claude/effort).

## Optional strategies and accounting

An advisor is useful only when the executor consults it and benefits from the guidance. Measure consult frequency against the executor alone and stronger single-model alternatives. Messages API advisor call/output/caching controls differ from native Claude Code; consult the [advisor reference](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool) rather than transferring settings between products.

For independent bulk work beyond one useful context, compare a capable coordinator with cheaper workers. Include planning, merging, and repairs. Prefer one loop for dependent steps sharing evidence. [Managed Agents orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration) is a separate deployment choice, not a required companion to this skill. Fast mode buys output speed at premium rates; it is not a savings strategy or a guarantee of lower end-to-end latency.

Price uncached input, cache reads, writes at their actual TTL, output/thinking, retries, and tool charges. Haiku's prompt tier includes cached input. Warm-cache Fable/Opus comparisons can differ from their uncached token-price ratio. With advisor or compaction, use the complete `usage.iterations` breakdown when present, charging advisor iterations at that advisor's rate. Do not add the top-level executor totals again and double-count. Otherwise use the documented top-level usage. Compare measured completed-task outcomes using the [cost guide](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) and [evaluation procedure](claude-code-runtime.md#evaluate-a-routing-change).
