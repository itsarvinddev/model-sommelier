# Routing inside T3 Code

The running host decides which tools and settings are available. This guide applies to any listed provider.

## Find the launch path

- Use native subagents for same-provider assignments they support when the host directs it. Check their own picker, profiles or `list_agent_models` where available. Their selection can differ from the broker's.
- Use `delegate_task` where required, including other providers, separate checkouts, background tasks or user-specified settings. Follow current rules for reviews, follow-ups and completion. Never work around an unavailable requested target by launching a provider CLI.
- Before the first broker launch, reuse `orchestrator_capabilities` from this thread or call it once. If `team-up` already did this, use that result and any local additions. Follow host limits on subsequent calls, such as after an error or user-named provider change. Prefer an unfiltered catalog for general routing. Reserve `search` for a targeted lookup where permitted.

Track tool, `providerInstanceId` and exact model `id` together. Inspect all instances, including multiple accounts, router-backed instances (such as OpenRouter or CLIProxyAPI under a Claude instance) and ACP Registry or local ACP providers. Filter on `canRunChildTask`, `canRunCrossProviderChildTask` for cross-provider work, `constraints` (including organization managed-policy caps), allowed `runtimeModes` and the assignment's requirements. A disabled instance can list models, and some instance modes (such as ChatGPT-managed Codex) lack subagent support. Favorites are preferences among eligible routes. Use vendor guidance for the underlying model and the selected instance's schema for controls. Two gateways serving the same model do not give independent model judgments.

## Expand a local T3 shortlist

Use the [read-only helper](../scripts/t3_catalog.py) for **unfiltered local** capabilities with omissions, favorites or an inherited model. T3 can pin legacy entries in the live list. Prefer a full live inventory with lifecycle data where supported. Skip local matching for remote environments, searches or an uncertain data directory. Search counts apply only to the matches.

With Python 3.9+ and local reads available, run `python3 "<skill-directory>/scripts/t3_catalog.py" --unfiltered` from the installed skill. Supply JSON on stdin from the existing result. Include eligible instances, every listed ID in order, any `favorite` flags and the inherited instance when present. The input can look like this.

```json
{"inheritedProviderInstanceId":"studio-2","providers":[{"providerInstanceId":"studio-2","driverKind":"studio","canRunChildTask":true,"constraints":[],"models":[{"id":"lab/current","favorite":true}],"omittedModels":1}]}
```

- Keep live controls and permissions. Mark `additionalModels` as snapshot candidates, match by instance and retain provider warnings. Show selectable reasoning levels and reported defaults. Use `role: "reasoning"` as metadata only. Pass the exact option ID and typed value for an authorized launch. With `optionsUnknown`, never assume an unverified control.
- Hide `isLegacy` entries and zero-based `listedLegacyIndexes` in the original live list before merging or numbering. `hiddenLegacy` counts both listed and recovered legacy entries. Keep `unresolved` separate and report its reason. Page long results in memory.
- On “Show legacy”, reuse the same input with `--include-legacy`. Mark legacy entries and append choices without changing existing numbers. For an exact user or roster pin, look up that ID only in the expanded result. Never choose legacy automatically or use it to retry a refusal.
- The helper checks provider identity, listed IDs, order and omission count. It skips retained, incomplete or over-24-hour snapshots. Workspace models can differ. If matching fails, keep the live list and label unknown status and gaps. Do not infer lifecycle from a model name.
- Use `--local` for a requested machine inventory only. It lacks project permissions. Do not persist the catalog, dump settings or turn a machine-only entry into a launch route.

## Build a target

1. Set `target.providerInstanceId` and `target.model` to the selected IDs. Preserve version, slash prefixes and punctuation. Labels and driver names may be ambiguous.
2. Build `target.options` from that model's option `id` and allowed `values`, preserving strings and booleans. Set an intended effort explicitly when supported. Possible names include `effort`, `reasoningEffort`, `thought_level` and `variant`. Even the same vendor can use different names across hosts. Do not copy `inheritedOptions` wholesale. Account for inheritance and the host's documented reset behavior if inherited paid options would violate a limit.
3. If effort is fixed, omit the field and disclose the limit. If the user requires a setting the selected route cannot represent, do not dispatch that assignment until resolved. Do not silently promote to a premium mode.
4. Requested supervision belongs in the top-level `runtimeMode` within parent permissions. Use native `isolation: "worktree"` if a separate checkout is required. A fresh child sees the task and the checkout it was given. Include essential project rules, exact inputs and a reachable change set. Do not rely on parent history, local uncommitted changes or a globally installed skill.

For example, if the chosen instance lists `variant` with values `low` and `high`, a request for high maps to `target.options.variant` with string value `high`. On a different instance inspect the model again, even if the display label is identical. A task brief is not a model selector.

## Verify

Treat `model` as requested and `executedModel` as observed only when populated. Check returned settings and results, and label missing evidence unknown. Stopping the parent thread also stops its delegated children. Provider enforcement varies by mode: Claude and Antigravity can still prompt in Full access, `fx` does not forward sub-agent prompts in Supervised, and older ACP agents can report cumulative totals instead of per-turn token usage. If a job fails, explain the reason once. Preserve explicit pins and respect host restrictions on retries and alternatives. A quota failure is a resource limit.

For local T3 usage and quota checks, `t3 usage limits` reads cached quotas without refreshing providers or spending reset credits, and `t3 usage tokens` or `t3 usage cost` prints JSON (use `--base-dir` or `T3CODE_HOME` for a custom data directory). Cost output estimates API prices and is not an exact bill.

A worker can load different profiles and global rules from its coordinator. T3 can use a private Antigravity `GEMINI_HOME`. See [installation](installing.md) for profile setup. Give each worker a self-contained assignment with the relevant constraints.
