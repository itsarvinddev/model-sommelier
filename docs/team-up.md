# team-up

Build a team from the providers and models your session can start. Your current model coordinates the work. Open roles are automatic, and you can choose any combination of builders, scouts and reviewers.

## Try it

| Intent | Request |
| --- | --- |
| Browse without spending on workers | “Team up, list the available providers, models and effort settings.” |
| Preview a plan | “Show me a team for CSV export without starting it. Use our included plans only.” |
| Start automatically | “Team up and add CSV export. Verify the downloaded rows match the current filter.” |
| Choose interactively | “Team up on CSV export. Let me pick the builder and first reviewer.” |
| Name just a provider | “Use our work account to build and pick the reviewers automatically.” |
| Get a second opinion | “Team up for a read-only second opinion on this diff. Don’t make edits.” |
| Change preferences | “For this project, let me pick the first reviewer every time. Leave the other roles automatic.” |

### A brief you can reuse in T3 Code

Fill in the facts you know. Omit fields that do not apply. The coordinator checks the project for missing context before asking for a decision.

```text
Constraints — [hard limits with units, data boundaries, permitted changes]
Project — [actual stack, provider, module and relevant interface]
Outcome — [decision to make, change to implement or behavior to review]
Non-goals — [explicit exclusions, if any]
Checks — [boundary cases, expected results and how the pieces work together]
```

Here is a fictional example for a decision.

> A puzzle booklet allows at most 24 clues per page. Keep the typeface and page size. Compare one and two columns in a short table covering readability, wrapping and implementation effort. Recommend a layout and explain how you would check 23, 24 and 25 clues, including one long clue. Advice only.

For an implementation, ask for the change and verification directly. The coordinator assigns work by ownership and dependencies, then checks the combined behavior. Running T3 Code does not imply that a project uses any particular framework or database.

## Install

```sh
npx skills add itsarvinddev/model-sommelier --skill team-up
```

You can also copy the complete `skills/team-up/` directory into the coordinating runtime's skills folder. Use `/team-up` in Claude Code or Antigravity, `$team-up` in Codex, or name the skill in Gemini CLI. Workers only need the assignments they receive. See [installation and T3 Code](../README.md#install) for both skills.

## Your team

### Browse and pick

A list or preview alone launches no workers and changes no files. The coordinator groups current models by provider instance, with selectable reasoning levels and the reported default. “No selector listed” means the host exposes no reasoning control. Separate settings such as fast mode or service tier are not reasoning levels. The native worker picker and the cross-provider broker can differ.

**Show legacy** reveals additional, labeled options without renumbering the initial choices. Favorites can also be legacy. A named legacy model or saved pin can be used when eligible. Automatic assignment stays with current models even after you open the legacy list.

For example, a host might return the following options. These names are illustrative.

| Choice | Instance | Model ID | Available settings |
| --- | --- | --- | --- |
| 1 | `studio-1` | `lab/v3:code` | `effort` low or high |
| 2 | `studio-2` | `lab/v3:code` | `depth` normal or deep |
| 3 | `west` | `review-7` | Fixed |

Reply “Builder 2 at deep, reviewer 3, automatic for the rest.” The numbers stay bound to the options you saw. If a choice becomes unavailable, the coordinator holds that assignment and explains the options. It will not give your number to a different model or change the account.

You can also skip the menu and say “Use lab/v3:code on studio-2 with depth deep to build, then choose the reviewer.” The coordinator keeps the whole model ID, uses the second account's control and leaves unrelated inherited options out. If the runtime only allows a tier or profile, the coordinator tells you which choices it can guarantee.

### Save a preference

Ask to save a role, or copy the [roster table](../skills/team-up/references/roster.md#members) into `.team-up/roster.md` for one project or `~/.team-up/roster.md` for a personal default. A project roster takes precedence. The request overrides that file for the current task. Existing role names, older column headings, exclusions, time limits and approved substitutes still apply.

| In a roster | Meaning |
| --- | --- |
| *auto* | Leave the field open to selection |
| *ask* in a model cell | Show a choice when that role is needed |
| An ID in backticks, including `auto` | Pin that literal ID |
| A provider instance with an open model | Pick within that account |

“Choose everyone automatically this time” temporarily reopens worker choices while keeping provider restrictions, supervision and spending limits. No catalog or lasting choice is saved without a request.

### How T3 model discovery works

T3 Code's [delegation list](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/mcp/OrchestratorMcpService.ts#L395-L446) can omit legacy models and shorten large catalogs. For an unfiltered local result, the [helper](../skills/team-up/scripts/t3_catalog.py) checks eligible instances with omissions, favorites or an inherited model. It reads T3's provider snapshots in `caches/` and model visibility and order preferences in `userdata/`. It uses `T3CODE_HOME` or `~/.t3` by default. For a custom T3 data directory, pass `--base-dir` with the same location T3 uses.

If T3 lists eight current models and reports 12 omitted, a matching snapshot must have all eight IDs in their original order and exactly 12 more visible IDs. If five of the 12 are legacy, the coordinator adds seven visible snapshot choices and reports five hidden. All omissions are accounted for. Use `--local --include-legacy` to see the additional five in the terminal. T3 checks actual access at launch.

The helper is read-only and requires Python 3.9+. It skips incomplete, retained and stale snapshots, using a conservative 24-hour age limit. T3 [stores machine snapshots without workspace overrides](https://github.com/pingdotgg/t3code/blob/v0.1.18/apps/server/src/provider/ProviderRegistry.ts#L693-L707). An equal count alone cannot guarantee identical membership. If local data is missing or inconsistent, or the result came from a search or remote environment, the coordinator keeps the live choices and explains the gap. A direct `--local` listing cannot determine project access.

### How automatic selection works

The coordinator first checks whether a route can do the work within the requested permissions, cost, data and tool limits. It then weighs the task, evidence from similar work and any relevant model guidance. A favorite helps break a tie. A new provider needs no code change.

A builder owns implementation and its checks. A scout handles bounded reading. A fresh reviewer gets the task and the change without the builder's conclusions. Different providers can bring different perspectives. Two aliases, accounts or gateways for the same underlying model vendor count as one provider. An unknown backend cannot establish provider independence.

For work across several modules, describe your goal, stack, required behavior, non-goals and one way to verify the result. The coordinator can infer known facts from your project. A [short example](../skills/team-up/references/continuity.md#set-the-scope-before-assigning-work) shows how to keep requirements intact across separate assignments.

The optional [model-sommelier](../README.md) skill helps with open choices and effort levels. It preserves the roster and shares the coordinator's discovery result. The [host guide](../skills/team-up/references/harnesses.md) explains how selection changes across runtimes.

## What to expect

| Work | Default team |
| --- | --- |
| Small edit or lookup | Direct. If you explicitly request a team on a small change, use the bounded team. |
| Bounded low-risk change | Coordinator or one builder, then one fresh reviewer |
| Several independent changes | One builder per item, at most three active, then up to three distinct other model providers reviewing the combined result |
| Production data, money, sign-in, permissions, privacy, migrations, concurrency or deletion | Full audit plus another reviewer where available. Settle the high-stakes plan first. |

One provider is enough to get started. A full same-provider review uses two fresh agents with different focuses. Without workers the coordinator can make a separate self-review pass, disclosed as such. A required member or independent review cannot be silently replaced.

### One go-ahead

The coordinator collects missing choices and approvals in one message. It honors conditions you already gave. “Merge to main and deploy to production once checks pass” needs no repeat confirmation when all the gates pass. “Deploy” with several possible targets needs a choice. A release manager's approval still follows your project's process.

A changed condition such as a failed final check stops the dependent step. A test passing on its own cannot turn a failed suite into a pass. If checks fail for a confirmed pre-existing reason, the coordinator reports it and asks about the next step once. It cannot waive mandatory project requirements.

### One audit, at most one re-check

Builders work on disjoint files. The coordinator integrates and checks the combined change, verifies reported problems and groups important behavior fixes for a single fresh re-check. It defers unrelated cleanup. An auditor can report zero findings. A last small repair after the re-check is explicitly disclosed.

The coordinator pauses before shipping if no review occurred, or if high-stakes work lacks confirmed different-provider coverage or changed behavior after the re-check. The report separates what was tested, merged, deployed and verified on real data.

### Which permission mode should I run it in?

Keep the mode that suits your project. [T3 permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md) and provider policies can still prompt for commands or edits. You can request supervision for one member. Supervision pauses for approval and does not guarantee read-only access. The coordinator checks that the reviewed files stayed unchanged.

### What happens when a worker stops?

The coordinator checks [available status and completion data](../skills/team-up/references/continuity.md#interpret-an-interruption). If the interface shows only a generic notice, the cause stays unknown. The coordinator checks for partial results and avoids duplicate work.

For a technical failure the coordinator checks for an unfinished job or partial changes before a safe retry. Permission requests go through the host's approval controls. A safety refusal leaves that assignment incomplete. The team preserves checks and continues independent permitted work without reassigning the refused task. Claude Code [documents different behavior for interactive sessions and subagents](https://code.claude.com/docs/en/model-config#subagents-switch-or-fail-without-asking).

Ask for a handover to record verified status, file paths, decisions, remaining constraints and up to three next steps. The handover grants no new access or approvals.

The default budgets are 15 minutes for a scout, 30 for a reviewer and 45 for a builder. The coordinator uses twice the budget as a deadline. Enforcement depends on the host's timeouts and notifications. Useful partial work is preserved. Only an approved stand-in can replace an assigned model. The coordinator reports actual execution when the host exposes it and labels unknowns.

More concurrent sessions can increase memory, tool and token use. The coordinator batches work when necessary. Neither skill enforces a provider's billing limits or promises savings.

## Learn more

- [Coordination instructions](../skills/team-up/SKILL.md), [selection rules](../skills/team-up/references/roster.md) and [sample briefs](../skills/team-up/references/briefs.md)
- [Earlier session observations and official sources](../skills/team-up/references/source-notes.md) and [behavioral scenarios](../skills/team-up/references/evals.json)

![Earlier team session observations and the rules they informed](../assets/team-up-card.png)

## License

MIT. See [LICENSE](../LICENSE).
