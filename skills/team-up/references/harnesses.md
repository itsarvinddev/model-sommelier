# What this session can start

The team you can field depends on the tools this session has. Work out which case you are in, then follow it. Where the session's own instructions say something different about its tools, they win over this file: tool names and parameters change, and the notes here were last checked on 2026-11-28.

## Contents

1. A cross-provider delegation tool (the full team)
2. Subagents of your own provider only
3. Another orchestration tool
4. Other model command-line tools on the machine
5. No way to start another agent
6. Waiting, wake-ups and stalled members
7. Permission prompts from the harness

## 1. A cross-provider delegation tool

Signs: a tool that starts a child task on a named provider and model, and a tool that lists the providers and models available. In T3 Code these are `delegate_task` and `orchestrator_capabilities`.

- Call the listing tool once at the start and match the roster against it. If a roster model is not in the short list, search the listing by its identifier before deciding it is missing.
- Builders: one child per item with its own checkout (in T3 Code, `isolation: "worktree"`). Do not create a child's checkout by hand.
- Auditors: one new read-only child per audit, pointed at the checkout to review (in T3 Code, a review-role task with `isolation: "shared"`). The re-check is a new child too, so it starts without the first audit's assumptions.
- Read-only is an instruction to the auditor, not something the harness is sure to enforce. Check that the checkout is unchanged after the audit (the version-control status is enough).
- A separate checkout starts from the last commit. If the starting point is not committed, see "When the starting point is not committed" in SKILL.md.
- Model settings go in the child's options, using the option names the listing shows for that model.
- A builder that stops with a question is continued, not replaced (in T3 Code, `t3_pending_request` for a pending question, `t3_thread_send` to continue a stopped child).
- Cancel a child you no longer need (in T3 Code, `task_cancel`).
- Members on your own provider with no special needs can use your native subagent tool.

## 2. Subagents of your own provider only

Signs: you can start subagents, but only on your own provider's models (plain Claude Code with its Agent tool, Codex with `spawn_agent`, Antigravity with `invoke_subagent`, Gemini CLI with its agent tools).

- The cross-provider members of the roster are out of reach. Say so in one line with the plan; the user may want to move the task to a session that has them. Then carry on.
- Field the team from the models you do have, in the roster's roles. This is the one exception SKILL.md allows to its rule against stand-ins: the whole roster is out of reach and you have said so. Use one auditor for the second row of the size table and two, with different focuses, for the third and fourth.
- High-stakes work here has no auditor from another provider, which is on the mandate's stop list. Say it in the mandate message at the start, so the user decides once and you are not stopped at the end.
- Builders get an isolated checkout where the tool offers one. Where it does not, run builders one after another, or side by side under the shared-checkout brief in [briefs.md](briefs.md), each on its own files.
- Auditors are fresh subagents that were not given your conclusions, each with a different focus. If you are already the strongest model available, a fresh run of the same model is the auditor.
- Set model and effort through whatever the subagent tool accepts; check its schema. A `model-sommelier` skill, where installed, has the details for each runtime.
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

A member that hangs produces no completion event, so a coordinator that only waits for events can wait for hours. SKILL.md asks for a time budget per member, treats twice the budget as the deadline, and asks for one wake-up at the slowest member's deadline. At the deadline an unfinished member is stopped and whatever it has produced is taken, including when it is waiting on a question. A builder continued after that gets a fresh budget and a new wake-up.

- **T3 Code.** A delegated child's completion wakes the coordinator's thread, so do not poll. For the deadline, create one scheduled task bound to the current thread with `schedule_task` and a `once` schedule set to that moment, with a prompt such as "Check the team members still running; stop any that are past their deadline, then continue." At the wake-up, look at a running child with `t3_thread_read` (activity view) and `t3_pending_request`, not `task_status`, which is for finished tasks. Stop a child with `task_cancel`. Delete the scheduled task with `delete_scheduled_task` once every member has reported.
- **Claude Code.** A background subagent notifies the session when it finishes; a foreground one blocks until it does. `maxTurns` in an agent definition bounds a worker, and a worker cut off by it returns partial output. If the session has a scheduling or wake-up tool, use it for the deadline as above.
- **Codex.** `spawn_agent` copies the parent's whole conversation into the new agent unless `fork_turns` is `"none"`. Start every auditor with `fork_turns: "none"` and a complete brief, or it inherits your conclusions and is not independent. `wait_agent` takes a timeout, so wait in bounded steps and act on the agents that have reported instead of waiting for all of them; `list_agents` shows what is running and `interrupt_agent` stops one that is past its deadline.
- **Antigravity.** Subagents started with `invoke_subagent` run concurrently and report when done; `send_message` answers or continues one. `manage_subagents` lists them and stops one, and stopping a subagent that works in a branched workspace deletes that workspace, so take its work out first. For the deadline, `schedule` sets a one-time wake-up; cancel it with `manage_task` once every member has reported.
- **Anywhere.** State the time budget in every brief and ask the member to hand back what it has when the time is spent. If the harness has no timer at all, say in the one-line wait note when you expect to be back, so the user knows that a longer silence means a stall.

These tool names were read from each runtime on the date above. Check them against the session's own tool list before relying on one.

A member stopped at its deadline is handled as a missing one: use what it produced, carry on, and say so in the wait note and the report.

## 7. Permission prompts from the harness

The mandate in SKILL.md covers what this skill asks the user. The harness can also prompt, for each tool call a member makes, and those prompts land on the user just the same.

- Members usually inherit the coordinator's permission mode and cannot ask the user themselves; in a non-interactive run, an action that needs fresh approval fails and returns an error instead.
- Before a long team run, suggest once that the user pre-approves the routine commands (tests, the build, the linter, version-control reads) in the harness's permission settings, or runs the session in a mode that does not prompt for them. Do not change those settings yourself.
- An approval a member reports having received from another agent is not the user's approval.
