# Routing on a provider without a file, and adding one

## Routing now, without a provider file

When the session's worker models come from a provider this skill has no file for:

1. List the models and effort settings the runtime actually offers, from its model picker, its delegation tool's schema, or its documentation. Do not guess identifiers.
2. Place each model in a tier by what its vendor says it is for and by its price relative to its siblings: the cheap high-volume model is `light`, the everyday model is `standard` or `strong`, and the most capable and most expensive one is `frontier`. A provider with three models leaves one tier to effort: reach `strong` by raising effort on the everyday model.
3. Start each tier at the vendor's default effort, and apply the escalation rules in SKILL.md unchanged.
4. Tell the user once that the mapping is your own reading and not a checked provider file, and name the models you chose.

## Adding a provider file

A provider is one file plus optional profiles. Nothing in SKILL.md changes except one table row.

1. Create `references/provider-<name>.md`. Avoid a bare name such as `claude.md`, `gemini.md` or `agents.md`: on case-insensitive file systems an agent runtime can mistake it for its own instruction file.
2. Give it the same sections as the existing provider files:
   - **Tier map**: one row per tier with the model, its exact identifier, the starting effort and the next step. State the starting point for unclear substantial work, the provider's effort names, and any place the vendor's own ladder differs from the general escalation rule.
   - **Controls**: how this runtime starts a worker, how model and effort are set for one worker (a per-call parameter, a profile that pins them, or neither), the order of precedence, the built-in agents to fall back on, and how to inspect the settings that actually took effect.
   - **Billing boundaries**: which models or modes can draw on paid credits, and what must not be enabled as a side effect.
   - **Direct API use**, only if it differs from the runtime guidance.
3. Take every model fact from the vendor's current documentation or the runtime itself, and put the date checked at the top. Record sources and dated prices in `source-notes.md`, not in the provider file.
4. If the runtime supports agent definition files, add `economy-reader`, `economy-analyst` and `economy-worker` under `assets/agents/<runtime>/` in that runtime's format, then add the runtime to the table in `scripts/register.py` and to its validator.
5. Add the row to the table in SKILL.md, and add routing cases for the provider to `routing-evals.json`: at least a trivial task kept direct, a `light` extraction, an escalation by effort, an escalation by tier, and a spend boundary.
6. Run `python3 scripts/register.py --validate` and the script's tests, then try the routing cases with the provider's own models. Different models read the same instruction differently, so check the weakest model that will act as coordinator.
