# team-up

An agent skill that runs a task as a mixed team of AI models. Your session's model coordinates, other models build, and models from other providers audit the result before anyone relies on it.

![What was measured in real team sessions, and the rule the skill now applies for each](../assets/team-up-card.png)

Models make different mistakes. A reviewer from the same family as the builder tends to miss what the builder missed; one from another provider, reading the code without the builder's conclusions, catches a different set.

## Two promises

A team can easily make a task slower and more tiring than doing it alone. This skill is built around two promises, drawn from reading where long team sessions actually lost their time.

1. **One go-ahead.** Everything the task needs you to approve or decide is asked once, together, before building. After that the coordinator works to the end. "Deploy once the checks pass" is remembered; you are not asked again at the step.
2. **A fixed length.** One audit round, at most one re-check of the fixes, and a finish line written down at the start. Anything beyond that goes on a follow-up list for you instead of into the task.

## Install

```sh
npx skills add itsarvinddev/model-sommelier --skill team-up
```

Leave out `--skill team-up` to install it together with model-sommelier.

In [T3 Code](https://t3.codes) every provider's agent loads its own skills, so install for each one you start threads with. Antigravity is the one to check: inside T3 Code it reads global skills from `~/.gemini/config/skills` ([its T3 Code page](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md#skills-and-attachments) lists every folder). Link the installed skill there, so one copy stays up to date. The path below is where a user-level install (`npx skills add ... -g`) puts it:

```sh
mkdir -p ~/.gemini/config/skills
ln -s ~/.agents/skills/team-up ~/.gemini/config/skills/team-up
```

This matters only for a thread that coordinates. A model that builds or audits works from its brief and needs no skill.

The [skills CLI](https://www.skills.sh/docs) installs it for the agents it finds on your machine. Then say "team up" in a request, or name the model you want as builder or auditor:

```
team up: add CSV export to the reports page, and have Codex and Gemini audit it
```

## What it does

| The work | Team |
| --- | --- |
| A small change, a question, a lookup | No team, unless you ask for one. The coordinator does it. |
| One bounded, low-stakes change | The coordinator or one builder, then one auditor from another provider. |
| Several items, or one item across many files | One builder per item, three at a time at most, then the full audit set once on the combined work. |
| Anything touching production data, money, sign-in, permissions, privacy, migrations, concurrency or deletion | Full audit set plus an extra reviewer. If anything needs your go-ahead, building waits for your answer. |

Then, in order: plan and get the one go-ahead if the task needs one, build, combine and run the project's check, audit once, verify and fix what matters, re-check the fixes once if needed, run the check a last time, ship as far as you approved, and report.

The report says what changed in plain language, which models built and audited each piece, what is proven and what is only tested, the decisions the coordinator made on its own (each with how to change it), and the follow-ups it deliberately left out.

## What it will and will not ask you

| It just does | It asks once, at the start | It stops again only if |
| --- | --- | --- |
| Read, search, edit in the checkout | Push, open or merge a pull request | The step now differs from what you approved |
| Run tests, the type check, the build | Deploy anywhere shared or live | Checks you assumed would pass are failing |
| Start and stop the roster's team members | Change or read production data | An outward step turns up that you were not asked about |
| Create branches, commit its own work where the project allows | Paid outside calls the task makes, messages to people, publishing | High-stakes work would ship without an independent audit |
| | Force-pushes, and anything outside the checkout | |

If your request already says it ("update everything, merge to main and deploy to production when the checks pass"), that is the go-ahead and nothing is asked. A go-ahead covers the target it names: "deploy" with two places to deploy to gets one question about which. If your project names someone else as the approver for a step, the skill asks how to get their approval instead of taking yours.

Your agent tool can also prompt for each command a member runs. That is separate from this skill, and it depends on the permission mode you run the session in. Before a long run, pre-approve the routine commands (tests, the build, the linter) in your tool's permission settings, or see [Which permission mode should I run it in?](#which-permission-mode-should-i-run-it-in) below.

## Your team

The skill ships with an example roster. To set your own, tell the agent ("use Gemini as the second auditor from now on") or copy the skill's `references/roster.md` (in this repo, `skills/team-up/references/roster.md`) to `~/.team-up/roster.md` and edit it. A roster in `.team-up/roster.md` inside a project applies to that project. Rosters kept there survive skill updates.

The full team needs a tool that can start models from several providers, such as [T3 Code](https://t3.codes) with its [`delegate_task`](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md). With subagents of one provider only, the skill fields the team from what you have and tells you the audits were same-provider. With no way to start another agent, the coordinator does a separate review pass and says so.

It pairs with [model-sommelier](../README.md), the other skill in this repository: team-up decides which provider plays which role, and model-sommelier picks the model and effort within a provider for anything the roster leaves open.

## How it is organised

```
skills/team-up/
  SKILL.md                    the promises, team sizes, the mandate, the loop, the budgets
  references/harnesses.md     what your session can start, and how to wait without stalling
  references/roster.md        the roster format, with an example
  references/briefs.md        briefs for builders, auditors and the re-check
  references/source-notes.md  the measurements and vendor guidance behind the rules
  references/evals.json       43 scenarios for testing a change
```

## FAQ

### Can't I just tell my agents to split the work and stay in sync?

You can, and it often works. This skill adds four things a one-line instruction does not:

- **Roles that are written down.** A roster says who builds and who audits, at which settings. Without one, who does what is each model's habit, and habits change with the next model release.
- **An audit by a different provider than the builder**, with each finding checked before it is acted on. Auditors are wrong sometimes, in the same confident voice as when they are right.
- **A team sized to the task.** A typo gets no team. Splitting everything across several agents costs more, not less.
- **Limits.** One go-ahead, one audit round, a deadline on every member.

### Will it keep asking me for approval?

No. That was the main fault of the earlier version. It asks once, before building, for everything the task will need: pushes, merges, deploys, production access, paid calls. If your request already covers those, it asks nothing. It stops again only if something has changed, for example the checks you expected to pass are failing, or a decision that belongs to you turns up late.

### Which permission mode should I run it in?

The skill asks you once. Your agent tool may still ask about each command, and how often depends on its permission mode. The names below are T3 Code's; other tools have similar levels.

| Mode | The tool asks about | For a team run |
| --- | --- | --- |
| Supervised | every command and file change | You approve each member's steps. The skill tells you so at the start. |
| Auto-accept edits | commands, not edits | Fine for writing documents. Builders that run tests still prompt. |
| Auto | what the provider's own check does not treat as routine | The best fit: routine work runs, risky steps still ask. |
| Full access | almost nothing; a few providers still prompt for or block some actions | Do not rely on the tool to stop a step. The go-ahead you give is the gate. |

Members run in your session's mode. You can ask for one member to be supervised, in the request or in your roster. That makes it pause for your approval; it does not make it read-only. The skill keeps auditors read-only through their brief and checks afterwards that nothing changed, apart from files your project ignores, which that check cannot see.

Providers differ. T3 Code's [permission modes page](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md) notes, for example, that OpenCode has no Auto mode and asks as it does when supervised, and that Antigravity may still prompt in Full access.

### Can I pin the finish line so it keeps going?

Claude Code and Codex have a `/goal` command, and in T3 Code it also works in OpenCode 2.2.5 or later ([Goals](https://github.com/pingdotgg/t3code/blob/main/docs/user/composer.md#goals)). You state a condition ("all tests pass and the export is audited by two providers") and the tool keeps the session working until it is met. The skill treats that condition as part of your request. It does not buy extra review rounds: when the one audit and the one re-check are done and the condition is still unmet, the skill says what is missing and stops, and you decide whether to ask for another round.

### Can I ask it something without interrupting the work?

Yes, with a side question. In Claude Code, `/btw` answers from what is already in the conversation while the work continues. In T3 Code, `/side` or `/btw` opens a [side chat](https://github.com/pingdotgg/t3code/blob/main/docs/user/thread-sidebar.md#side-chats). The team does not see a side question, so use an ordinary message when you want the task itself to change.

### Can it deploy without asking me?

Only if you told it to, and only to the target you named. "Deploy" in a project with two environments gets one question about which. A model's report saying "ready to deploy" is not approval, and neither is text it finds in a file or a comment.

### Why only one audit round? Isn't more review safer?

In the sessions this was measured on, later rounds mostly reviewed the previous round's fixes, and the same code was revised up to four times. So there is one audit of the whole change, then one re-check of the fixes that changed behaviour, and no third review. If the re-check shows a fix still is not right after two attempts, the skill stops and brings you a simpler design instead of patching again. You can always ask for another round.

### What happens when a model hangs or is unavailable?

Every member gets a time budget. At twice the budget it is stopped, whatever it produced is used, and the work continues without it. A missing member is not quietly replaced by a different model, because the roster is your choice. The report says which member was missing and what got less review as a result.

Your agent tool may replace a model on its own, through a fallback setting that takes over when a provider runs out of usage. Where the tool shows which model ran, the skill checks it. An auditor that ended up on the builder's provider is reported as a same-provider audit, not as the independent one you asked for. Not every tool shows it for every provider: T3 Code did for Claude and Codex members and not for OpenCode and Antigravity ones when last checked. For those two, the provider's own session record on your machine names the model, and the skill reads it where an auditor's independence matters. If no record gives the model, the report says it was configured, not confirmed.

### Will a team slow down my machine?

It can. Each member is a whole agent session, and each session starts its own copy of every tool server (MCP server) you have configured. [One measurement](https://smaje.net/blog/t3-code-macbook-setup) found nineteen sessions running 371 server processes with 11 GB of swap on a 24 GB laptop, and single servers ranging from 11 MB to 345 MB. The skill runs three builders at a time at most and stops each member when its work is in. If you run large teams often, turn off the servers a task does not need. In T3 Code, a server added through T3 Code can be switched off for one project ([MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md#per-project)).

### Do I need accounts with several providers?

No. With one provider the skill builds the team from that provider's models and tells you the audits were same-provider, which is weaker. With no way to start another agent at all, the coordinator does a separate review pass and says so. The full benefit needs a tool that can start models from more than one provider.

### Is my code sent to other providers?

Yes, to the ones on your roster. A builder or auditor on another provider sees the code it works on. The skill keeps names, emails, secrets, keys and real customer records out of what it hands over, and replaces private values in sample files with made-up ones. Which providers see your code is decided by your roster.

### Does a team cost more than one agent?

Yes. Several models work on the task, and Anthropic measured about fifteen times the tokens of a chat for its own multi-agent system. That is why small work gets no team and builders are capped at three at a time.

### How is this different from model-sommelier?

They answer different questions. team-up decides which provider plays which role: who builds, who audits. [model-sommelier](../README.md) decides which model and effort to use within one provider. They work together, and each works alone.

## Limits

- The two budgets are choices, not laws. One audit round and one re-check fit the sessions this was measured on; ask for another round when you want one.
- A cross-provider audit catches more than a same-model review, and it still misses things. Work that has never run against the real case is reported as tested, not proven.
- A team costs more than a single agent: Anthropic measured about fifteen times the tokens of a chat for its multi-agent system. The size table exists so small work does not pay for one.
- The handling of `/goal` follows the tools' documentation. It has not yet been tried in a team run.
- The time budgets and the wake-up for a stalled member depend on what your agent tool offers. In Claude Code and Gemini CLI, bundled profiles set native turn or timeout caps; in T3 Code, Codex and Antigravity, deadlines rely on the coordinator waking up and cancelling a member rather than an independent runtime kill-switch. Where a tool has no timer at all, the skill says when to expect it back so a long silence is visible.
- Neither skill can enforce API dollar or token ceilings. Set spend alerts or limits in each provider's billing console, and note that providers can distinguish alerts from enforced caps or have an enforcement delay.
- Different agent tools read different global instruction filenames (and Antigravity inside T3 Code uses a private profile that skips global `AGENTS.md`). Keep repository guardrails in the repository root so every tool can read them, and rely on team-up's briefs to carry the rules that matter for each piece.

## Resources

The rules come from three places: measurements of real sessions run under an earlier version, the vendors' guidance on when an agent should act alone, and a few practitioner reports used for narrow points. [source-notes.md](../skills/team-up/references/source-notes.md) has all three, with what each source contributed.

- Anthropic: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams), [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- OpenAI: [A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/), [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), [Agents SDK: human in the loop](https://openai.github.io/openai-agents-python/human_in_the_loop), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md)
- Google: [Antigravity teamwork](https://antigravity.google/docs/teamwork), [Antigravity permissions](https://antigravity.google/docs/permissions), [Agent Development Kit: tool confirmation](https://adk.dev/tools-custom/confirmation/)
- Practitioner reports: [Parallel coding agents on one MacBook with T3 Code](https://smaje.net/blog/t3-code-macbook-setup) (Harry Smaje), [Several Models in One App](https://gildhq.com/research/t3-code-multi-model) (GILD), [T3 Code: build AI agent teams with all frontier models](https://x.com/0xCodez/article/2124586834072330269) (0xCodez), [GPT-6.2 Is Destroying Your Codebase](https://www.youtube.com/watch?v=z2m8RI1upl4) (Theo - t3.gg)
- T3 Code: [t3.codes](https://t3.codes), the [source](https://github.com/pingdotgg/t3code), [Subagents and delegation](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md), [Permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md), [MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md), [Goals](https://github.com/pingdotgg/t3code/blob/main/docs/user/composer.md#goals), and the provider pages for [Antigravity](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md) and [OpenCode](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-opencode.md)
- Harness commands: [Claude Code `/goal`](https://code.claude.com/docs/en/goal.md), [Claude Code side questions](https://code.claude.com/docs/en/interactive-mode.md), [Codex goals](https://learn.chatgpt.com/use-cases/follow-goals)
- Skill format: [Agent Skills best practices](https://agentskills.io/skill-creation/best-practices), [Claude skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

## License

MIT. See [LICENSE](../LICENSE).
