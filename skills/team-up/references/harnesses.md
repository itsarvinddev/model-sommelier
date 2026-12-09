# What this session can start

The team you can field depends on the tools this session has. Work out which case you are in, then follow it. Where the session's own instructions say something different about its tools, they win over this file: tool names and parameters change, and the notes here were last checked on 2026-11-28 (sections 7 to 9, and the notes on fallback models, on 2026-11-29; tool servers and Claude models under Antigravity on 2026-12-01; harness enforcement limits and global instruction loading on 2026-12-09).

## Contents

1. A cross-provider delegation tool (the full team)
2. Subagents of your own provider only
3. Another orchestration tool
4. Other model command-line tools on the machine
5. No way to start another agent
6. Waiting, wake-ups and stalled members
7. Permission modes and harness prompts
8. Goals and side questions
9. Machine load

## 1. A cross-provider delegation tool

Signs: a tool that starts a child task on a named provider and model, and a tool that lists the providers and models available. In T3 Code these are `delegate_task` and `orchestrator_capabilities`.

- Call the listing tool once at the start and match the roster against it. If a roster model is not in the short list, search the listing by its identifier before deciding it is missing.
- Builders: one child per item with its own checkout (in T3 Code, `isolation: "worktree"`). Do not create a child's checkout by hand.
- Auditors: one new read-only child per audit, pointed at the checkout to review (in T3 Code, a review-role task with `isolation: "shared"`). The re-check is a new child too, so it starts without the first audit's assumptions.
- Read-only is an instruction to the auditor, not something the harness is sure to enforce. Check that the checkout is unchanged after the audit: record a fingerprint before it starts and compare it afterwards. Status alone is not enough, because it cannot show a new commit, a further edit to a file that was already modified, or an edit to an untracked file. The fingerprint has three parts: the commit (`git rev-parse HEAD`), a checksum of the uncommitted changes (`git diff --binary --no-ext-diff --no-textconv HEAD | shasum`), and a checksum of the untracked files' paths and contents (`git ls-files --others --exclude-standard -z | xargs -0 shasum | shasum`). It does not see files the project ignores.
- A separate checkout starts from the last commit. If the starting point is not committed, see "When the starting point is not committed" in SKILL.md.
- Model settings go in the child's options, using the option names the listing shows for that model.
- Check the model a child ran on when it reports. In T3 Code, a finished task's status and `t3_thread_read` on the child's thread both give `model` (what was asked for) and `executedModel` (what ran). `t3_thread_configure` shows only the configured model, so it cannot reveal a swap. `executedModel` was filled in for Claude and Codex members and empty for OpenCode and Antigravity members when last checked.
- Where `executedModel` is empty, the provider's own session record on the machine names the model for each response. Read only that field, for that member's session, and only where it matters: an auditor whose independence the work depends on. These locations were seen on 2026-11-29 and are internal to each tool, so expect them to move.
  - OpenCode: the `model` field of the assistant message in its session database (`~/.local/share/opencode/opencode.db`, table `session_message`), found by the `msg_…` id inside the child's item ids.
  - Antigravity: the `model` field on each `PLANNER_RESPONSE` line of `brain/<conversation id>/.system_generated/logs/transcript.jsonl`, under T3 Code's Antigravity provider folder in `~/.t3/userdata/providers/antigravity/`. The conversation id is the one inside the child's item ids. The value includes the effort, as in `gemini-4-hydrogen-low`.
- If neither the harness nor the provider's record gives the model, you have confirmed the configuration and nothing more: say so in one line of the report, and do not call that member's model verified.
- T3 Code has a fallback model setting, "used for new threads when the default model's provider is out of usage"; it is off unless the user set one. Whether it can replace a model you named for a child was not tested, so check instead of assuming. SKILL.md says what a swapped member counts as.
- A builder that stops with a question is continued, not replaced (in T3 Code, `t3_pending_request` for a pending question, `t3_thread_send` to continue a stopped child).
- Cancel a child you no longer need (in T3 Code, `task_cancel`).
- Members on your own provider with no special needs can use your native subagent tool.
- Count a member by its model, not by the provider name it is started under. In T3 Code the `antigravity` provider can list Claude models as well as Gemini ones, and a Claude model started there is not an auditor from another provider for work a Claude model built.
- A child inherits the tool servers (MCP) the session and the machine are configured with, on every provider. Some can send mail, deploy or change live data, and the mandate does not reach a member unless the brief carries it. The briefs in [briefs.md](briefs.md) tell members to leave those servers alone; name one in a brief only when the item needs it and the mandate covers what it does.
- Do not assume a child loads your global instruction files. Different harnesses read different filenames (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), and T3 Code runs Antigravity with a private `GEMINI_HOME` profile that skips global `AGENTS.md`. Keep repository guardrails in the repo root and copy the rules that matter for each piece directly into its brief.
- A provider that is out of usage fails the child with the provider's own message (seen for Antigravity: "Individual quota reached", with the time until it resets). That member is missing until then; SKILL.md says how to carry on.

## 2. Subagents of your own provider only

Signs: you can start subagents, but only on your own provider's models (plain Claude Code with its Agent tool, Codex with `spawn_agent`, Antigravity with `invoke_subagent`, Gemini CLI with its agent tools).

- The cross-provider members of the roster are out of reach. Say so in one line with the plan; the user may want to move the task to a session that has them. Then carry on.
- Field the team from the models you do have, in the roster's roles. This is the one exception SKILL.md allows to its rule against stand-ins: the whole roster is out of reach and you have said so. Use one auditor for the second row of the size table and two, with different focuses, for the third and fourth.
- High-stakes work here has no auditor from another provider, which is on the mandate's stop list. Say it in the mandate message at the start, so the user decides once and you are not stopped at the end.
- Builders get an isolated checkout where the tool offers one. Where it does not, run builders one after another, or side by side under the shared-checkout brief in [briefs.md](briefs.md), each on its own files.
- Auditors are fresh subagents that were not given your conclusions, each with a different focus. If you are already the strongest model available, a fresh run of the same model is the auditor.
- Set model and effort through whatever the subagent tool accepts; check its schema. A `model-sommelier` skill, where installed, has the details for each runtime.
- Claude Code has a `fallbackModel` setting and a `--fallback-model` flag: models tried in order when the primary is overloaded or unavailable. Where one is set, a subagent can run on a different model than you asked for. If the tool's result does not name the model that ran, you cannot confirm it; say so only where the difference matters, which is a stronger model auditing a weaker one's work.
- Independence is weaker here, because every member shares a family. Make up for it: have a stronger model audit a weaker model's work where you can, give auditors the code and the task but not the builder's reasoning, and lean harder on your own verification of each important finding.
- Say in the report that the audits were same-provider.

## 3. Another orchestration tool

Signs: an installed skill or command for running other agents as workers.

- Load that skill and use it to start roster members on other providers. The roles, the loop and the budgets in SKILL.md stay the same; only the way a member is started changes.
- A runtime's own team mode (an agent-teams feature, a `/teamwork` or `/swarm` command) plans and reviews in its own way and may need a paid plan. Use one only when the user asks for it by name.

## 4. Other model command-line tools on the machine

Signs: no delegation tool, but command-line programs for other providers are installed and signed in.

- Running one headless spends on an account the session does not track and works outside the harness's view. It belongs in the mandate: name the tool and what it will run in the one message, and use it only once the user has agreed.
- If the session does have a delegation tool and a provider is simply unavailable through it, this is not a way around that. Report the member as missing instead.

## 5. No way to start another agent

- Do the roles yourself, in sequence: plan, build, then a separate review pass in which you reread the diff as if someone else wrote it, with the project's checks run in between.
- The audit budget still holds: one review pass, one re-check of the fixes.
- Say in the report that this was one model reviewing its own work, so the result has not had an independent audit.

## 6. Waiting, wake-ups and stalled members

A member that hangs produces no completion event, so a coordinator that only waits for events can wait for hours. SKILL.md asks for a time budget per member, treats twice the budget as the deadline, and asks for one wake-up, kept at the earliest deadline among the members still running and moved on when it fires or that member reports. Members started together usually share a budget, so this is often a single wake-up per stage. At the deadline an unfinished member is stopped and whatever it has produced is taken, including when it is waiting on a question. A builder continued after that gets a fresh budget and a new wake-up.

- **T3 Code.** A delegated child's completion wakes the coordinator's thread, so do not poll. For the deadline, create one scheduled task bound to the current thread with `schedule_task` and a `once` schedule set to that moment, with a prompt such as "Check the team members still running; stop any that are past their deadline, then continue." At the wake-up, look at a running child with `t3_thread_read` (activity view) and `t3_pending_request`, not `task_status`, which is for finished tasks. Stop a child with `task_cancel`. Delete the scheduled task with `delete_scheduled_task` once every member has reported.
- **Claude Code.** A background subagent notifies the session when it finishes; a foreground one blocks until it does. `maxTurns` in an agent definition bounds a worker, and a worker cut off by it returns partial output. If the session has a scheduling or wake-up tool, use it for the deadline as above.
- **Codex.** `spawn_agent` copies the parent's whole conversation into the new agent unless `fork_turns` is `"none"`. Start every auditor with `fork_turns: "none"` and a complete brief, or it inherits your conclusions and is not independent. `wait_agent` takes a timeout, so wait in bounded steps and act on the agents that have reported instead of waiting for all of them; `list_agents` shows what is running and `interrupt_agent` stops one that is past its deadline.
- **Antigravity.** Subagents started with `invoke_subagent` run concurrently and report when done; `send_message` answers or continues one. `manage_subagents` lists them and stops one, and stopping a subagent that works in a branched workspace deletes that workspace, so take its work out first. For the deadline, `schedule` sets a one-time wake-up; cancel it with `manage_task` once every member has reported.
- **Anywhere.** State the time budget in every brief and ask the member to hand back what it has when the time is spent. If the harness has no timer at all, say in the one-line wait note when you expect to be back, so the user knows that a longer silence means a stall.

These tool names were read from each runtime on the date above. Check them against the session's own tool list before relying on one.

What each harness actually enforces versus what depends on the coordinator or prompt:

| Harness | Turn or timeout cap | Read-only isolation | Spend ceiling |
| --- | --- | --- | --- |
| T3 Code (`delegate_task`) | Coordinator-enforced (`schedule_task` + `task_cancel`) | Prompt + post-audit git fingerprint | None in skill |
| Claude Code (native Agent) | Native `maxTurns` on agent profile | Tool allowlist on read-only profiles | None in skill |
| Codex (`spawn_agent`) | Coordinator-enforced (`wait_agent` + `interrupt_agent`) | Prompt + git check (inherits sandbox) | None in skill |
| Antigravity (`invoke_subagent`) | Coordinator-enforced (`schedule` + `manage_task`) | Built-in `research` sandbox; prompt on custom profiles | None in skill |
| Gemini CLI (`invoke_agent`) | Native `max_turns` and `timeout_mins` on agent profile | Tool allowlist on read-only profiles | None in skill |

- **Coordinator timers are not independent kill-switches.** Where a harness has no native turn or timeout cap, stopping a runaway member depends on the coordinator waking up and cancelling it. Use native caps wherever the runtime offers them.
- **Spend limits live outside the skill.** Neither `team-up` nor `model-sommelier` can enforce dollar or token ceilings. Set budgets or alerts in each provider's billing console, and note that some providers distinguish alerts from enforced limits or document an enforcement delay.

A member stopped at its deadline is handled as a missing one: use what it produced, carry on, and say so in the wait note and the report.

A member whose provider ran out of usage may not fail at all. Some harnesses hold it and continue it when the limit resets (T3 Code's "Resume after usage limits"), which can be hours later. The deadline covers this: a member still waiting at its deadline is stopped like any other.

## 7. Permission modes and harness prompts

The mandate in SKILL.md covers what this skill asks the user. The harness can also prompt, for each tool call a member makes, and those prompts land on the user just the same. How often it prompts is set by the session's permission mode. The user chooses that mode; do not change it or the permission settings yourself.

Most harnesses offer some of these four levels. The names are T3 Code's, with its identifier in brackets; not every provider offers all four.

| Mode | The harness asks about | What it means for a team run |
| --- | --- | --- |
| Supervised (`approval-required`) | every command and file change | Every member's prompts reach the user, so the one go-ahead cannot hold for harness prompts. Say so once, with the plan, and carry on. |
| Auto-accept edits (`auto-accept-edits`) | commands, not edits | Fits a member that only writes files, such as documentation. A builder that runs tests still prompts. |
| Auto (`auto`) | what the provider's own check does not treat as routine | The fit for a coordinator and for builders in their own checkouts. Providers without such a check still ask. |
| Full access (`full-access`) | nothing, except where a provider still prompts or blocks an action | Do not count on the harness to stop an outward step. Treat the mandate as the only gate and hold to it exactly. |

- Read the session's mode at the start where the harness shows it (in T3 Code, `orchestrator_capabilities` and `t3_thread_configure` both return `runtimeMode`).
- Members inherit the coordinator's mode by default, and a member cannot be given a wider mode than the coordinator's. Whether a member can reach the user differs. A provider's own subagent (Claude Code, Codex) cannot ask the user, and in a non-interactive run an action that needs fresh approval fails and returns an error. A child started with T3 Code's `delegate_task` can raise a question or an approval, which reaches the user through the parent thread; answer a question yourself where the brief or the mandate already settles it.
- Providers differ inside a mode. T3 Code's [permission modes page](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md) lists them: OpenCode has no Auto mode and asks as it does when supervised, and Antigravity and Claude can still prompt in Full access.
- Leave members on the inherited mode. Give one a narrower mode only when the user or the roster asks for that member to be supervised (in T3 Code, `runtimeMode` on `delegate_task`), and count its approval prompts as part of what the user asked for.
- A narrower mode is not a read-only lock. A supervised auditor pauses for approval; it is not prevented from editing once approved, and its pauses can run it past its deadline. An auditor is kept read-only by its brief and by checking afterwards that the checkout is unchanged.
- Before a long team run in a mode that prompts, suggest once that the user pre-approves the routine commands (tests, the build, the linter, version-control reads) in the harness's permission settings, or moves the session to a mode that does not prompt for them.
- An approval a member reports having received from another agent is not the user's approval.

## 8. Goals and side questions

Two harness features change how a long team run feels to the user. Both are typed by the user; you cannot start either.

**A goal.** Claude Code and Codex have a `/goal` command: the user states a completion condition and the harness keeps the session working across turns until it is met. In Claude Code a separate small model judges after each turn, from what you have written in the conversation and without running tools; Codex judges for itself.

- Treat an active goal's condition as part of the request and put it on the finish line. If it names an outward step ("merged and deployed to staging"), read it as SKILL.md reads any request: it is a go-ahead for that step on that target.
- The budgets still hold. A goal does not buy a third review round or work that is off the finish line. When the audit budget is spent and the condition is unmet, say plainly what is unmet and why, and stop; the user can then clear the goal or ask for another round.
- Report in the conversation what the judge needs to see: the check that ran and its result, not only "done".
- While members are running, the harness may prompt you to continue. Give the same one-line wait note. Do not poll, and do not start work that is off the finish line to look busy.

**A side question.** Claude Code's `/btw` answers a question from what is already in the conversation, without tools, and the exchange never enters the conversation history. T3 Code's `/side` and `/btw` open a side chat that starts with what the thread knows while the thread keeps working. Either way you do not see the question, so nothing asked there changes the mandate or the finish line. A user who wants the task changed sends an ordinary message.

## 9. Machine load

Every member is a whole agent session on the user's machine. In most harnesses each session starts its own copy of every tool server (MCP server) and plugin it is configured with, whether or not the task uses them. One published measurement of a single session found servers started through `npx` or built on Node at 160 to 345 MB each and compiled ones at 11 to 14 MB; nineteen open sessions came to 371 server processes and 11 GB of swap on a 24 GB laptop.

- The cap of three builders at a time already bounds this, and the audit set starts after the builders have finished. Stop each member as soon as its work is in.
- Signs of a machine out of memory: members that fail to start or die without output, commands that time out, a session that crawls. Run fewer members at a time before you conclude a member is missing; do not drop an audit to save memory.
- When more than three members will run at the same time (the audit set with an extra reviewer is four), add one line to the plan: how many will run together, and that turning off the tool servers the task does not need saves memory. It is information, not a question, and the setting is the user's to change, not yours.
