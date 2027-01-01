# What this session can start

Use the current host's tool descriptions and instructions. Read discovery for every inventory or selection request, then only the relevant launch and recovery sections. Catalogs change. A public model page, installed CLI or example in a guide cannot establish that a particular worker is available.

## Discover the catalog

1. Use the host's read-only delegation catalog and native worker picker, including `list_agent_models` where offered. Reuse current results. Request the full catalog where supported, following available pages. No trial launches, credentials, account changes or paid probes.
2. Keep **launch tool + provider instance ID + model ID** together. Retain the display labels, actual model vendor when known, permitted options and defaults, permissions, tool or modality limits and any launch constraints. Preserve punctuation, casing and gateway prefixes. A profile or inherited route may be the only selectable unit.
3. Inspect every instance, including unfamiliar ones and multiple accounts for a provider. Deduplicate only identical routes. Distinguish native-only choices. Exclude blocked, exhausted and unsuitable routes from automatic use. A listed model can still fail to launch.
4. For T3 Code, [expand a local shortlist](#expand-a-local-t3-shortlist) first. Retain known entries and use supported lookup for requested or saved IDs within the host's call limits. Searches can be incomplete too. Report unresolved counts where supplied. Say “not visible in this list” when that is all the evidence supports.
5. Group current models by provider instance. Show exact IDs, selectable reasoning levels in host order and the reported default, if any. Distinguish “no selector listed” from unknown controls. Hide host-marked legacy IDs behind “Show legacy” with a count. A heading or an older-looking version cannot establish legacy status. Report blocked instances separately. Stop without launching or editing. For a plan show only proposed roles and material gaps.

Choose from this inventory using [roster rules](roster.md). Keep catalog data in the session. Do not persist account details, settings or the catalog as a side effect.

## T3 Code and other brokers

- Use native workers for same-provider tasks when directed, provided they can honor the chosen account, isolation and settings. Use `delegate_task` for other providers, separate worktrees, background work or requested settings as the host requires. A broker's catalog does not describe the native spawn tool.
- In T3 Code call `orchestrator_capabilities` once per thread before the first broker task. If already called by either skill, reuse it. Prefer an unfiltered call for general discovery. Reserve `search` for a targeted lookup where permitted. Repeat only when the host permits, such as after a tool error or a user-named provider change.
- Check `canRunChildTask`, `canRunCrossProviderChildTask` for cross-provider work, `constraints` (including organization managed-policy caps) and `runtimeModes`. Use `target.providerInstanceId` and `target.model` from the selected entry. A driver name cannot distinguish accounts, router presets or ACP Registry backends.
- Construct `target.options` from that model's option IDs and allowed values, preserving boolean and string types. Set intended effort explicitly when available. Inspect each entry even if another host serves the same model. Do not copy unrelated `inheritedOptions`. If the intent is to clear a conflicting inherited setting, check the host's reset behavior. A narrower requested `runtimeMode` belongs at the top level.
- Builders can use `isolation: "worktree"` where supported. Let the host create it. Supply the necessary committed base, or use the shared-checkout approach in [briefs](briefs.md). For review use a fresh review task on the exact combined state. A child with a separate checkout needs a reachable commit or complete patch including new files. Verify that remote workers can see the evidence and are permitted to receive it.
- Follow the broker's returned instructions for each running task. In T3 Code use `task_cancel` for an unneeded delegate. Stopping the parent thread also stops delegated work. Resolve questions against the mandate and continue the same builder where supported. Do not poll running tasks. Use a fresh invocation for a re-check.
- Count the returned `executedModel` when supplied. A requested `model`, a configured fallback, the picker and a worker's self-description establish no actual execution. If absent, use authorized host-provided execution metadata or mark it unconfirmed. Do not trawl private transcripts or account files.

Other brokers may use entirely different fields. Match the same concepts to the live schema. If an exact pin cannot be represented, hold it. Do not work around a missing route with a nested CLI, an unapproved service or a different provider.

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

## Native agents

| Host | What to check |
| --- | --- |
| Codex | `spawn_agent` model and reasoning settings require a fresh `fork_turns: "none"` where supported. Full history can inherit settings and your conclusions. Use fresh reviewers with self-contained briefs. A registered role's TOML may override a spawn. |
| Claude Code | Agent calls may accept only model aliases and optional effort. A definition can pin a full ID. Check effective settings, forced overrides, tool allowlists and `maxTurns`. Do not override a deliberate profile pin. |
| Antigravity | `invoke_subagent` may offer only a `Model` tier. File pins can win. No tier guarantees an exact ID. Inheritance follows the executor. Confirm the selected workspace and available tools. |
| Gemini CLI | `invoke_agent` may expose only an agent name and prompt. Use a suitable registered profile or inheritance. Check file model pins and time or turn limits. |
| Other | Use listed model, profile, sandbox and effort controls. Omit fields the tool lacks. Treat a required but unavailable setting as unresolved. |

Do not assume global rules or installed profiles travel with a child. In particular T3 can use a private Antigravity home. Include consequential project rules directly in every brief. A gateway can run another vendor's model. Use the underlying vendor for independence and the actual route for billing and permissions.

## Reduced teams

With only one provider, keep open assignments on it. Use fresh contexts, separate review focuses and a stronger reviewer where available. For a full set use two fresh reviewers. Report same-provider coverage and verify the consequential findings yourself. A named reviewer on another provider stays unresolved.

Without a child tool, perform direct work and one distinct review pass over the diff or artifact where the user allows it. State that review was by the author. A required independent reviewer cannot be replaced this way. Preserve the high-stakes shipping decision and the same audit budget.

## Permissions and resources

Leave permissions inherited unless a narrower mode was requested. A child cannot exceed its parent's permissions, and an organization managed policy can cap all threads. A supervised session can prompt for each member's actions, while some providers still prompt even in Full access (Claude, Antigravity) or do not forward sub-agent approval prompts in Supervised (`fx`). Explain once that the user can pre-approve routine commands in the host's settings if allowed. Do not change those settings. Supervision pauses for approval and does not enforce read-only access.

Where possible choose an actual read-only sandbox or tool allowlist. For review, compare the starting and ending checkout state including HEAD, index, tracked changes, untracked paths and contents. Status alone misses a new edit to an already modified file. Protect unrelated work. If the snapshot changed during review, identify which conclusions still apply and report incomplete coverage.

For more than three simultaneous workers (excluding the coordinator), mention the worker count and that disabling unused tool servers can save memory. Leave the choice to the user. If capacity is limited, batch workers without dropping review coverage. Avoid enabling paid teams, workflows or persistent settings.

## Waiting and recovery

First determine whether work stopped for safety, permission, capacity, timeout or a technical failure. If uncertain, preserve the partial result and check the host's status before retrying. The [stop rules](../SKILL.md#when-a-member-is-missing-or-fails) take precedence over ordinary timeout recovery and team substitutions.

Use the roster's budget or 15 minutes for a scout, 30 for a reviewer, 45 for a builder. Ask each to return its partial result at budget. Twice the budget is the deadline. Native caps can stop work sooner. A coordinator deadline is only as reliable as the host's notifications and timeout support. Neither is a spending limit.

- Advance independent work. When blocked, use completion events or a bounded native wait such as `wait_agent`. Follow the host if it requires returning control. Keep one permitted deadline wake-up for the earliest active member where available. Move it as members finish and clear it when done. Do not install automations or poll. If no timer is available, disclose the expected time without promising automatic cancellation.
- Answer a member's question yourself if already decided. At the deadline inspect once, preserve work and stop the member, even if waiting on an answer. Some hosts remove an isolated workspace when cancelled. Save useful changes first. Respect user cancellations.
- For a partial builder, finish a small remainder locally or allow one narrower continuation of the same builder with a new budget. Then finish directly or report the specific blocker. An auditor's partial result covers only what it checked. Use the missing-member and shipping rules in `SKILL.md`.

A host goal contributes a finish condition, never more review rounds. If the audit budget is exhausted report any unmet condition and evidence. A side question need not interrupt unrelated work. Only a new instruction in the active task changes the mandate.
