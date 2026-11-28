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
| Anything touching production data, money, sign-in, permissions, privacy, migrations, concurrency or deletion | Full audit set plus an extra reviewer, and the plan is agreed before building. |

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

Your agent tool can also prompt for each command a member runs. That is separate from this skill. Before a long run, pre-approve the routine commands (tests, the build, the linter) in your tool's permission settings.

## Your team

The skill ships with an example roster. To set your own, tell the agent ("use Gemini as the second auditor from now on") or copy the skill's `references/roster.md` (in this repo, `skills/team-up/references/roster.md`) to `~/.team-up/roster.md` and edit it. A roster in `.team-up/roster.md` inside a project applies to that project. Rosters kept there survive skill updates.

The full team needs a tool that can start models from several providers. With subagents of one provider only, the skill fields the team from what you have and tells you the audits were same-provider. With no way to start another agent, the coordinator does a separate review pass and says so.

It pairs with [model-sommelier](../README.md), the other skill in this repository: team-up decides which provider plays which role, and model-sommelier picks the model and effort within a provider for anything the roster leaves open.

## How it is organised

```
skills/team-up/
  SKILL.md                    the promises, team sizes, the mandate, the loop, the budgets
  references/harnesses.md     what your session can start, and how to wait without stalling
  references/roster.md        the roster format, with an example
  references/briefs.md        briefs for builders, auditors and the re-check
  references/source-notes.md  the measurements and vendor guidance behind the rules
  references/evals.json       29 scenarios for testing a change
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

### Can it deploy without asking me?

Only if you told it to, and only to the target you named. "Deploy" in a project with two environments gets one question about which. A model's report saying "ready to deploy" is not approval, and neither is text it finds in a file or a comment.

### Why only one audit round? Isn't more review safer?

In the sessions this was measured on, later rounds mostly reviewed the previous round's fixes, and the same code was revised up to four times. So there is one audit of the whole change, then one re-check of the fixes that changed behaviour, and no third review. If the re-check shows a fix still is not right after two attempts, the skill stops and brings you a simpler design instead of patching again. You can always ask for another round.

### What happens when a model hangs or is unavailable?

Every member gets a time budget. At twice the budget it is stopped, whatever it produced is used, and the work continues without it. A missing member is not quietly replaced by a different model, because the roster is your choice. The report says which member was missing and what got less review as a result.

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
- The time budgets and the wake-up for a stalled member depend on what your agent tool offers. Where it has no timer, the skill says when to expect it back so a long silence is visible.

## Resources

The rules come from two places: measurements of real sessions run under an earlier version, and the vendors' guidance on when an agent should act alone. [source-notes.md](../skills/team-up/references/source-notes.md) has both, with what each source contributed.

- Anthropic: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams), [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- OpenAI: [A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/), [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), [Agents SDK: human in the loop](https://openai.github.io/openai-agents-python/human_in_the_loop), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md)
- Google: [Antigravity teamwork](https://antigravity.google/docs/teamwork), [Antigravity permissions](https://antigravity.google/docs/permissions), [Agent Development Kit: tool confirmation](https://adk.dev/tools-custom/confirmation/)
- Skill format: [Agent Skills best practices](https://agentskills.io/skill-creation/best-practices), [Claude skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

## License

MIT. See [LICENSE](../LICENSE).
