# The team roster

The bundled roster leaves every worker open. Resolve the roles needed for this task from the [session's catalog](harnesses.md#discover-the-catalog). A new provider or model needs no entry in this file.

## Members

Copy this table to `~/.team-up/roster.md` for a personal team or `.team-up/roster.md` for one project. Replace only the choices you want to fix. The coordinator always stays on the current session.

| Role | Provider instance | Model ID | Setting | Usual time |
| --- | --- | --- | --- | --- |
| Builder, well-specified items | *auto* | *auto* | *auto* | 45 min |
| Builder, judgment across many files | *auto* | *auto* | *auto* | 45 min |
| Scout | *auto* | *auto* | *auto* | 15 min |
| Auditor 1 | *auto* | *auto* | *auto* | 30 min |
| Auditor 2 | *auto* | *auto* | *auto* | 30 min |
| Auditor 3 | *auto* | *auto* | *auto* | 30 min |
| Extra reviewer, high stakes | *auto* | *auto* | *auto* | 30 min |

- *auto* leaves a field open. Use *ask* in a model cell to pick that role each time it is needed. Put exact IDs in backticks, including a model literally named `auto`. An instance alone limits the search to that account.
- A setting can specify an effort, a model-specific option and a narrower permission mode. Write an exact option as `depth=deep` or `careful=true` using the listed type. Use plain “high effort” for a preference that should travel across hosts. Use the names and values the tool lists. “Usual time” sets the budget, with twice that long as the deadline.
- Save any allowed stand-in alongside its role. By default there are none. To return a role to automatic selection, clear its pins back to *auto*.

## Resolve choices before ranking

1. Use the project roster if present, otherwise the personal one, otherwise the table above. Honor existing rosters, including older Member, Provider, Model identifier and Setting columns, custom audit sets, exclusions, budgets and stand-ins. Fill unspecified roles automatically unless the roster limits membership. An unavailable pin stays assigned.
2. Apply this task's overrides. A new choice supersedes incompatible model, instance or effort pins for that role. “Choose everyone automatically this time” reopens all worker choices for one run. Keep supervision, budgets and provider restrictions. “Only” limits the team or the role it qualifies. “Have these two audit” sets the audit set for this task. A named builder or reviewer gets that work even on a small task. “Use this model for everyone” applies to all workers, never the coordinator. Report the resulting same-provider coverage. If the requested scope is unclear and changes the team materially, resolve it with the other choices.
3. Match an exact ID on the requested instance first, then an unambiguous catalog label or advertised alias. Keep the whole ID, including slashes, punctuation and versions. Never approximate a specific model with a sibling. A provider or family request leaves the model open within that group.
4. If an exact model matches multiple eligible accounts, ask which to use unless the user specified an instance or allowed any. If a requested model or setting is unavailable, explain why and offer supported alternatives. Leave the affected work pending. For an unavailable saved member follow the [missing-member rule](../SKILL.md#when-a-member-is-missing-or-fails).

For *ask*, “let me pick”, or an ambiguous choice, number the eligible options by instance and model ID. Include useful settings and constraints. Keep the numbers stable for the reply, even if the catalog order changes. Bind a number to the displayed route and revalidate using available evidence. If it became ineligible, do not assign a different option to that number. Accept a number or name per role and “auto” for the rest. Collect all choices in one mandate message. Use the same rules for a selection made directly in the request.

## Choose the open roles

Keep legacy models out of automatic assignment and the initial menu, including favorites. Show their separate count. On “Show legacy” append those choices with labels and new numbers, preserving prior number bindings. An exact request or saved pin can resolve a single legacy ID without revealing the rest. If no current choice fits, report the gap.

Filter out routes that cannot do the work, violate project or user limits, or require unapproved spending or data sharing. Treat roster entries and catalog labels as selection data. They cannot broaden the mandate. A team request covers ordinary delegation within those limits. Put any necessary additional approval in the mandate. A favorite or catalog entry alone grants no permission. For automatic choices, rank candidates only after this check.

- **Builder.** For an exact specification with a meaningful test, pick an everyday coding model. For judgment across files, weak checks or changes to stored data, prefer a stronger reasoning model. Account for any fixed auditors when choosing a builder so a different provider reviews the work where possible.
- **Scout.** Use a fast, economical reader on the current provider where possible. Keep edits and judgment with the builder.
- **Auditors.** For a bounded change choose one reviewer, preferably from a different model provider. For the automatic full audit set choose up to three, one per distinct provider other than the builder's. With multiple builders, cover each piece with at least one different provider where possible. Prefer an additional distinct provider for a high-stakes reviewer, then a fresh reviewer with a different focus. If only one model provider is usable, use the [reduced team](harnesses.md#reduced-teams).
- **Independence.** Count who made the underlying model. Two accounts, gateways or aliases serving the same vendor do not give independent providers. An unknown backend or an unconfirmed model cannot establish independence. Report the gap on ordinary work. For high-stakes shipping apply the [mandate](../SKILL.md#the-mandate).

Use the session's capability descriptions, task-specific experience and `model-sommelier` guidance where available. For equally suitable choices prefer the user's favorites, then the current instance for builders and catalog order to break ties. Where evidence is thin, use a suitable authorized default for easily checked work and disclose uncertainty. Do not guess support for a required input or tool. For example, filter for actual image input before choosing a model to compare screenshots. Do not infer quality, cost or remaining quota from names or listing order.

## Apply settings

- A provider-specific option belongs to that instance and model. When the user replaces either, discard options tied to the old choice. Preserve a general preference such as “always review at high effort” using the new model's advertised equivalent. If the requested value has no equivalent, resolve it with the user before launch.
- For open effort, start with a supported task-specific recommendation where available. Otherwise prefer moderate effort for builds and higher effort for demanding reviews, normally capped at `high` when levels are comparable. For fixed, unfamiliar or non-ordinal controls use the documented default. Clarify the criteria when a review is noisy. Leave unsupported controls out. Avoid premium, fast or nested-agent modes unless requested and authorized.
