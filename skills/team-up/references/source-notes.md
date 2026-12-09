# Source notes

Where the rules in this skill come from. Three kinds of evidence: measurements from real sessions run under an earlier version of the skill, the vendors' own guidance, and a few practitioner reports. Read 2026-11-28; the practitioner reports and the harness facts at the end on 2026-11-29; review-precision and effort guidance rechecked across OpenAI, Anthropic and Google on 2026-12-09. The two budgets (one audit round and one re-check; two full check runs) are this skill's own choices, made from the measurements. No vendor page gives a number for review rounds.

## What the sessions showed

Five long sessions were read end to end: four product sessions, and the session that published the companion skill, model-sommelier. Counts are estimates made from the transcripts.

| Session | Length | What took the time |
| --- | --- | --- |
| Backend hardening | 291 turns over ten days | About 190 turns were wake-ups after a worker or job finished. Around 35 to 40 of roughly 90 user messages were a bare "yes", "go ahead" or "continue". Review loops ran 7, 6 and 5 rounds on three pieces of work. Every deploy was gated again after the kind of step had been approved. |
| Integration and billing | 19 turns | Few questions. Two turns ended asking for a go-ahead to commit locally. The full test suite ran at least six times. |
| Dependency update, first run | 57 turns over 14 hours | 40 turns were wake-ups. About six audit rounds. One auditor stalled for 5.6 hours and the user noticed, not the coordinator. The plan promised "each step gets its own yes", and asked questions the request had already answered ("update all"). |
| Dependency update, second run | 48 turns over 14 hours | About four audit rounds and thirteen audit runs. Rounds three and four reviewed fixes made in the round before, and found regressions those fixes had caused. One auditor stalled for 5.5 hours. Problems that predated the change were adopted into the task. |
| Publishing a skill | three audit rounds, eight audits | The first round found the defects that mattered. The second paid for itself only where it ran the work for real. The third found wording. |

Patterns across them:

1. **Approval per step.** Outward steps were asked about one at a time, and asked about again after a general go-ahead. Local, reversible steps (a commit, a branch) were sometimes gated too.
2. **Review of the review.** Each fix triggered a new round. Later rounds mostly examined the previous round's fixes, and the same code was revised up to four times. Findings shrank to rare paths and to problems that were there before.
3. **No deadline on members.** A coordinator that waits only for completion events never wakes when a member hangs.
4. **Growth.** Adjacent and older problems were taken into the task, and the full check was re-run after small fixes.
5. **Questions with an obvious answer**, decision menus, and offers ("say yes and I'll do it") that each cost a round trip.

The rules these produced: the mandate (ask once), "decide, do not ask", the audit budget, the check budget, time budgets with one wake-up, and the finish line with a follow-up list.

## Vendor guidance

Anthropic:

- [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices). The split this skill's mandate uses: take "local, reversible actions like editing files or running tests", and ask before actions that are "hard to reverse, affect shared systems, or could be destructive", with pushing, commenting, sending messages and changing shared infrastructure as examples. Also: "Only make changes that are directly requested or clearly necessary", and choose an approach and commit to it unless new information contradicts it.
- [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2). A vague approval list made the model hold back about half of routine requests, so name the routine steps that need no approval. An instruction containing "never" is treated as absolute, so state the wanted behaviour and its reason. Its "Finish the whole task" section is the basis for not ending a turn with an offer while work remains.
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Agents pause "at checkpoints or when encountering blockers"; stopping conditions such as a maximum number of iterations keep control; an evaluator loop fits when there are clear criteria and refinement adds measurable value; start with the simplest thing that works.
- [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system). Agents misjudge effort, so scaling rules belong in the instructions; a brief needs an objective, an output format, guidance on tools and clear boundaries; multi-agent runs use about fifteen times the tokens of a chat; most coding work has fewer truly parallel parts than research; a lead that waits for all workers can be blocked by one slow one.
- [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams). Three to five teammates for most work; each owns different files; "Pre-approve common operations in your permission settings before spawning teammates to reduce interruptions"; a team left unattended too long wastes effort; a teammate that stops on an error is given instructions or replaced.
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents). Subagents cannot ask the user; a grant that lasts the session applies to the whole session; a worker cut off by its turn limit returns partial output.
- [A practical guide to shipping with Claude Code](https://claude.dev/blog/the-work-after-you-open-a-pr/) and [Effort](https://platform.claude.com/docs/en/build-with-claude/effort) (rechecked 2026-12-09). Review effort trades coverage for confidence: lower effort focuses on high-confidence findings, whereas pushing into `xhigh` or `max` surfaces more lower-confidence or speculative findings and risks overthinking routine diffs. Anthropic's multi-agent Code Review pairs logic-only focus with a verification gate to keep false positives low.

OpenAI:

- [A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/). Two triggers for handing control to a person: a failure threshold ("Set limits on agent retries or actions") and high-risk actions that are "sensitive, irreversible, or have high stakes". Rate each tool low, medium or high by write access, reversibility and financial impact. Exit conditions include a maximum number of turns. Get the most from a single agent before adding more.
- [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals) and the [Agents SDK human-in-the-loop page](https://openai.github.io/openai-agents-python/human_in_the_loop). Pause before side effects; an approval can be for one call or can persist for later calls to the same tool; a persistent approval for a shell tool can reach further than intended, which is why the mandate stops again when the action differs from what was approved.
- [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md). Subagents inherit the parent's sandbox and approval settings; the parent waits for all requested agents and answers once; subagent work uses more tokens than a single agent; be careful with parallel work that writes.
- [Model selection guide](https://developers.openai.com/api/docs/guides/model-selection), [Models in ChatGPT and Codex](https://learn.chatgpt.com/docs/models?surface=app) and [Prompting GPT-6.2 in Codex](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra) (rechecked 2026-12-09). OpenAI recommends `gpt-6.2-sol` as the default for everyday coding and PR reviews (`gpt-6.1-sol` remains available, not deprecated), maps `medium` to routine checks, `high` to tracing a suspected cause across systems and `xhigh` only to multi-cause interactions where evals show a clear benefit, and treats code-review precision vs. recall as steerable via explicit review rules.

Google:

- [Antigravity teamwork](https://antigravity.google/docs/teamwork). A scoping phase ends in one confirmation, after which the team runs "autonomously without needing step-by-step prompts"; acceptance criteria are fixed in that first phase; workers do not edit the same file at once. This is the closest published design to the mandate and the finish line.
- [Antigravity permissions](https://antigravity.google/docs/permissions). Allow, ask and deny lists, with a mode in which "safe, reversible commands run without prompting" while risky or irreversible ones still ask.
- [Agent Development Kit, tool confirmation](https://adk.dev/tools-custom/confirmation/). Confirmation can be decided per call from the arguments, for example only above an amount.
- [Choosing a model](https://aistudio.google.com/docs/choosing-a-model) (rechecked 2026-12-09). Gemini 4 Neon defaults to `high` thinking for complex coding and review; reserve `xhigh` for hard multistep problems where `high` falls short because of added latency and token use.

## Practitioner reports

Individual people's write-ups, not vendor guidance. Each describes one setup, and none was reproduced here. They are used for narrow, checkable points only.

- Harry Smaje, [Parallel coding agents on one MacBook with T3 Code](https://smaje.net/blog/t3-code-macbook-setup) (31 Oct 2026, updated 5 Nov). Nineteen Claude sessions on a 24 GB laptop came to 371 tool-server processes and 11 GB of swap; servers started through `npx` weighed 161 to 345 MB each and compiled ones 11 to 14 MB; removing eight servers took about 870 MB off each new session. Source of the machine-load section in `harnesses.md`. Also: nothing enforces a reviewer's read-only instruction, so it stays in the brief.
- GILD, [Several Models in One App](https://gildhq.com/research/t3-code-multi-model) (undated; its method cites readings from 1 Nov 2026). One model's check rejected 417 of 1,287 page additions written by another provider's builders, and the check ran in both directions. The additions are sourced research pages, not code, and the post does not say how many rejections were right, so this supports cross-provider review only loosely. It also states that a delegated child sees only its task prompt.
- 0xCodez, [T3 Code: build AI agent teams with all frontier models](https://x.com/0xCodez/article/2124586834072330269) (23 Nov 2026). A setup guide that collects the two reports above with others. It prompted five additions: builders share ports and local databases even in separate checkouts; members start no agents of their own; an audit focus on the inputs a real user sends; the machine-load note; and the notes on permission modes, goals and side questions. Three of its rules were not adopted because they work against the two promises: an approval of the plan on every task, three review rounds, and a reviewer run in a supervised mode. Some of its screenshots and price cards are recreations, by its own labels.
- Theo (t3.gg), [GPT-6.2 Is Destroying Your Codebase](https://www.youtube.com/watch?v=z2m8RI1upl4) (Dec 2026). Reports reviewer/coder "death loops" in which a noisy reviewer (`gpt-6.2-sol` and `gpt-6.2-astra` flagging speculative edge cases) paired with a compliant builder expanded a 581-line fix to 61,000 lines (~$1,200 equivalent API usage) while Antigravity skipped global `AGENTS.md`. Not reproduced here, and OpenAI's official docs still designate `gpt-6.2-sol` as the PR-review default, so the bundled example roster kept `gpt-6.2-sol` rather than rolling back globally. Combined with all three vendors' effort/confidence guidance, it prompted six updates on 2026-12-09: aligning the bundled Codex builder (`medium`) and Auditor 1 (`high`) with vendor defaults and adding precision as a roster criterion; tightening the auditor brief (concrete realistic failure paths, top-5 cap, explicit clean pass); defaulting minor findings to follow-ups; adding a fix-pass brief with builder pushback and forbidding raw audit dumps; adding coordinator `git diff` bloat and protected-path checks; and documenting what each harness actually enforces plus the global instruction-file caveat. Spend-cap wording reflects [OpenAI's project limits documentation](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform), which notes enforcement delays.

## Harness facts checked for the 2026-11-29 additions

- T3 Code, read from the running session's tools and the app's own settings text: four permission modes (`approval-required`, `auto-accept-edits`, `auto`, `full-access`); a child's mode cannot exceed the coordinator's, and a narrower mode pauses for approval without making the child read-only; a fallback model "used for new threads when the default model's provider is out of usage", off by default; "Resume after usage limits"; `/side` and `/btw` side chats. Whether the fallback model can replace a model named for a delegated child was not tested.
- Claude Code: [`/goal`](https://code.claude.com/docs/en/goal.md) sets a completion condition, and a small model checks it after each turn without calling tools; [`/btw`](https://code.claude.com/docs/en/interactive-mode.md) answers from the conversation, with no tool access, and the exchange never enters the history. The `fallbackModel` setting is described in Claude Code's settings schema.
- Codex: [`/goal`](https://learn.chatgpt.com/use-cases/follow-goals) keeps the session working toward one objective, and the model itself decides when it is reached.
- Not yet tried: a team run with a goal active. The rules for it in `harnesses.md` follow from the documentation, not from a run.

## First run under the 2026-11-29 rules

One end-to-end run in T3 Code, on a small test project whose tests bind a fixed port and empty a shared data file: three features, three builders in parallel, four auditors, one re-check. It took 29 minutes and asked the user nothing.

- Held: every builder, auditor and the re-check got its own port and data file, and the shared data file was untouched; every brief told its member to start no agents; the real-user-input focus found a search fault with non-English letters; one audit round and one re-check; each finding was reproduced with a failing test before it was fixed.
- Corrected afterwards: the note on checking a member's model first pointed at a tool that returns the configured model. The executed model is in the thread's run list, and only for some providers. The machine-load note said "a large team" and did not fire with four members running; it now names a number.
- Tested afterwards with six one-line probes (two OpenCode models, two Antigravity models, and a Codex and a Claude model as controls): T3 Code filled in the executed model for Codex and Claude and left it empty for all four others. OpenCode's session database and Antigravity's transcript each record the model per response, and both matched what was asked for, on the probes and on the run's two auditors from those providers. No real swap was observed, so that those records would show one is expected, not proven.
- Not covered by the run: a supervised member, a real fallback swap, a machine short of memory, `/goal` and side questions.

## Checks made on 2026-12-01

Prompted by two first-hand posts on keeping several agents in step inside T3 Code ([setup notes](https://x.com/akacronos/status/2127502791522316510) and the [thread](https://x.com/akacronos/status/2127481016520769652) in which a T3 Code developer confirms its shared tool-server settings), and checked on one machine with a probe per provider.

- A child sees what its own agent loads. Claude, Codex and OpenCode children listed this skill; an Antigravity child did not until the skill was placed in `~/.gemini/config/skills`, because T3 Code runs Antigravity with a private profile that links only that folder.
- Tool servers are shared with every provider's child, which is why the briefs now tell members to leave them alone.
- The `antigravity` provider listed Claude models next to Gemini ones, and a Gemini child failed with "Individual quota reached" while a Claude one under the same provider ran.
- T3 Code's own pages agree with the probes and add detail: [subagents and delegation](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md) (a delegated child cannot exceed its parent's permission mode, and stopping the parent stops its children), [MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md) (servers are shared with every provider and can be switched off per project), [permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md) and [goals](https://github.com/pingdotgg/t3code/blob/main/docs/user/composer.md#goals).
- A widely shared "T3CODE.MD" setup file, by its own footer rebuilt from published telemetry and not written by T3 Code's author, was read and not adopted: it moves work to another vendor on a usage limit, ends each part with "next?", and asks before every push or merge.

## Skill format

- [Agent Skills best practices](https://agentskills.io/skill-creation/best-practices) and [Claude skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): a third-person description that says what the skill does and when to use it, a short SKILL.md with detail in reference files linked directly from it, and testing with every model that will use it.
