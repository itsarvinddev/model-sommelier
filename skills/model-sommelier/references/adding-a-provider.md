# Route an unfamiliar model

No file, profile installation or model-name convention is required to use a new provider.

1. Start with the **launch tool's** visible choices, per-model controls, limits and permissions. Keep exact IDs including gateway prefixes and distinguish provider instances. Resolve user pins before ranking open choices. For list-only requests, show what is known and mark incomplete results.
2. Check hard requirements such as input type, context, tool access, output format, data location, plan and checkout. Unknown support for a required feature needs confirmation. Avoid sending user data or starting a paid trial to find out.
3. Prefer successful local examples of similar work, then official model descriptions and supported defaults. An extraction specialist can fit light work, a coding generalist standard work and a proven complex reasoning model demanding work. A single generalist can cover several tiers. Use effort to address missing depth only if the model supports it. Cost, release number and names such as “Pro” are insufficient evidence of quality.
4. If all you know is an ID, honor a usable explicit selection. For automatic selection prefer a suitable known or inherited route within scope. If none is known, describe the uncertainty and offer the eligible choices. For a low-risk, well-checked task an authorized default can be tried with a clear acceptance test. Never invent missing controls or assume an unidentified backend supplies independent review.
5. State any provisional mapping once. Report actual checks and observed settings where available. Stop on a refused pin and offer a valid alternative for approval. Reconsider an open choice only within existing authorization.

For example, one local model exposes text and tools, another handles images but cannot edit. The first can own a tested code change. The second can extract screenshot observations for it if both routes are approved. Neither choice implies a universal tier ranking.

## When the task is an API integration

Only when building or debugging an authorized application integration, use its configured client and account scope to obtain current metadata. Runtime delegation still requires a route from the host. A worker inventory request alone needs no network calls to vendors.

| API | Discovery contract |
| --- | --- |
| [Claude models](https://platform.claude.com/docs/en/api/models/list) | Follow `has_more` with `after_id` set to the prior `last_id`. Inspect returned `capabilities` when present. |
| [OpenAI models](https://developers.openai.com/api/reference/resources/models/methods/list) | Follow `has_more` with `after` set to `last_id`, keeping sort order. A model ID and owner alone do not specify available tools or effort levels. |
| [Gemini models](https://aistudio.google.com/api-reference/models/list-models) | Follow `nextPageToken` as `pageToken` with other parameters unchanged. Check `supportedGenerationMethods` and token limits. |
| [DeepSeek models](https://api-docs.deepseek.com/api/list-models/) | Read the returned `data` array. Inspect optional modalities, `effort.supported_levels`, `effort.default_level` and `api_capabilities` per protocol. |

Test with local fixtures covering repeated IDs, missing metadata, partial pages and a changed selection. Stop on a repeated cursor or conflicting response and report incomplete coverage. Do not infer missing capabilities from vendor branding or forward credentials to another endpoint.

## Add maintained guidance

When repeated use warrants it, add `references/provider-<name>.md` and link it from `SKILL.md`. Document the checked date, exact IDs as examples, supported inputs, useful starting points and exceptions, runtime controls and precedence, verification and billing boundaries. Keep SDK parameters separate from host settings. Link the primary sources in `source-notes.md`.

Add cases to `routing-evals.json` for routine work, an explicit selection, an unsupported option, effort and capability changes, and an access limit. A runtime with installable worker definitions may also need profiles in `assets/agents/<runtime>/`, registration support and tests. A vendor reachable through an existing gateway needs no invented runtime. Run `python3 scripts/register.py --validate` and the registration tests before behavioral checks.
