# The team roster

The roster says which model plays which role and at what setting. This bundled file is the default and an example to copy. A user's own roster lives outside the skill folder, in `~/.team-up/roster.md` or in `.team-up/roster.md` inside a project, so that updating the skill never overwrites their choices. SKILL.md says which file wins.

Example last checked against a live model list: 2026-11-28 (effort defaults rechecked against provider guidance: 2026-12-09).

## How to read it

- Match a member by its model identifier first. If the identifier is absent, a label match counts only when it is plainly the same model under a new identifier. A different model from the same family is not a match; treat that member as missing.
- The provider names and option names below are the ones one cross-provider delegation tool uses (T3 Code). Another tool will name them differently: match on the model, and use the option names your own tool lists.
- Use each setting as written. Do not lower one to save cost or raise one on your own. The one exception is a value the session does not offer for that model: use the nearest lower value it does offer and say so in the report.
- Roles and settings the user names in a request win for that task. Do not rewrite the roster to match unless they ask for the team itself to change.
- "Usual time" is the member's time budget. SKILL.md treats twice this as the member's deadline.
- A member runs in the session's permission mode. To have one member supervised, so that it pauses for the user's approval, write the mode next to its setting (in T3 Code, `runtimeMode: "approval-required"`). `harnesses.md` says what each mode costs in prompts; a member cannot be given a wider mode than the session's.

## Members

| Role | Member | Provider (T3 Code name) | Model identifier | Setting (T3 Code option) | Usual time |
| --- | --- | --- | --- | --- | --- |
| Coordinator | the session's own model | (unchanged) | (unchanged) | as the user set it | |
| Builder, well-specified items | Codex GPT-6.2 Sol | `codex` | `gpt-6.2-sol` | `reasoningEffort: "medium"` | 45 min |
| Builder, judgment across many files | Claude Opus 5.5 | `claudeAgent` | `claude-opus-5-5` | effort `medium` | 45 min |
| Scout (reading, search, logs) | a light model | the session's own provider | as `model-sommelier` routes, or the provider's cheapest model | default | 15 min |
| Auditor 1 | Codex GPT-6.2 Sol | `codex` | `gpt-6.2-sol` | `reasoningEffort: "high"` | 30 min |
| Auditor 2 | Gemini 4 Neon | `antigravity` | `gemini-4-neon` | `thought_level: "high"` | 30 min |
| Auditor 3 | DeepSeek V4.1 Flash | `opencode` | `deepseek/deepseek-flash` | `variant: "max"` | 30 min |
| Extra reviewer, high stakes | Claude Opus 5.5 | `claudeAgent` | `claude-opus-5-5` | effort `high` | 30 min |

"The full audit set" in SKILL.md means Auditors 1, 2 and 3. With fewer providers reachable, it means one auditor from each provider the session can reach other than the builder's. With no other provider at all, `harnesses.md` gives the count.

Choosing a builder: an item is well-specified when the brief can state the exact behaviour wanted and a test can check it. Work that changes stored data (a repair script, a migration, a backfill) counts as judgment work, however clear the specification looks.

## Filling in your own

1. List what your session can start (its delegation tool's model listing, or its subagent types).
2. Pick a builder you trust for everyday work, and auditors from providers other than the builder's that stick to concrete defects rather than noisy speculative nitpicks. Independence comes from the provider being different, more than from the model being bigger.
3. Set auditors one step higher than builders, capped at `high` by default, as the example does. A build at the top setting is slower for little gain, and pushing routine audits above `high` increases latency, token spend and lower-confidence speculative findings; reserve `xhigh` or `max` for tasks where evidence shows `high` is missing real bugs.
4. Write the exact identifiers and option names your tool lists, and date the change in the log below.

## Notes on the members

- **The most capable models can draw on paid credits.** Being available is not permission to spend: use a frontier model only for the hardest work and only within spending the user has already allowed. If a roster member needs spending permission the user has not given, ask for it in the mandate message; without it, treat that member as missing and do not substitute another model unless the roster or the user allows one. Running the roster's ordinary members is covered by the user asking for the team.
- **An auditor that shares a model with the builder** is still useful because it starts fresh, but the independent view comes from the other providers. Give it the focus the others were not given.
- **The top effort settings are slow and can add review noise.** OpenAI, Anthropic and Google all note that effort above `high` increases latency, token use and lower-confidence findings, and practitioner reports flag GPT-6.2 Sol and Astra as prone to speculative nitpicking in review loops when unchecked. This is a note for whoever edits the roster: keep routine audits at `high` (or lower if an auditor gets noisy), write a higher setting into the roster only on evidence that `high` misses real bugs, and consider a quieter model (for example `gpt-6.1-sol` on OpenAI) if a reviewer stays noisy despite a strict brief. A coordinator does not raise or swap a setting on its own (see "How to read it").

## What has been seen so far

Observations from real runs, for the user to weigh. They do not change the roles above. Record the date, the task's rough size, and what the member did well or badly.

- (none yet)

## Stand-ins

None approved. If a member is unavailable, say so and carry on with the rest (see "When a member is missing or fails" in SKILL.md). The user may name a stand-in here, per member, with a date.

## Change log

- 2026-11-28: example roster published with the skill.
- 2026-11-29: added the note on a permission mode per member. No member changed.
- 2026-12-09: aligned Codex builder (`medium`) and Auditor 1 (`high`) with OpenAI, Anthropic and Google effort guidance; added reviewer precision as a roster selection criterion.
