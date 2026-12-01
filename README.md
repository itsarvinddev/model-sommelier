# model-sommelier

An agent skill that picks a suitable worker model and reasoning effort for delegated work, so a coding agent finishes substantial tasks with less usage. It works with Claude, OpenAI (ChatGPT and Codex) and Gemini models, and adding a provider means adding one reference file.

![The four tiers and the models each one maps to for Claude, OpenAI and Gemini](assets/model-sommelier-tiers.png)

It does three things:

- Keeps small work direct. A typo fix or a lookup never needs a subagent.
- Sends each delegated piece to the cheapest tier that can do it well: file search and log parsing to a light model, scoped changes to a standard one, hard engineering to a strong one, and only the hardest work to the frontier model.
- Escalates on evidence. A worker that skipped steps gets more effort; a worker that tried properly and still failed gets a stronger model.

Your main model, your effort setting and anything you asked for explicitly are left alone. The skill cannot bypass plan limits and does not promise a saving; it removes work that did not need doing.

## Two skills in this repository

| Skill | What it decides | Guide |
| --- | --- | --- |
| `model-sommelier` | Which model and effort a worker gets, within one provider | This page |
| `team-up` | Which provider plays which role: who builds, who audits | [docs/team-up.md](docs/team-up.md) |

They work together and each works alone. team-up runs a task as a mixed team of models with one go-ahead up front and a fixed length; when model-sommelier is installed, team-up uses it to pick the model for any member its roster leaves open.

![What was measured in real team sessions, and the rule team-up now applies for each](assets/team-up-card.png)

## Install

One command installs both skills:

```sh
npx skills add itsarvinddev/model-sommelier
```

To install only one, name it:

```sh
npx skills add itsarvinddev/model-sommelier --skill model-sommelier
npx skills add itsarvinddev/model-sommelier --skill team-up
```

The [skills CLI](https://www.skills.sh/docs) installs for the agents it finds on your machine. The rest of this page is about model-sommelier. Then invoke it by name (`/model-sommelier` in Claude Code and Antigravity, `$model-sommelier` in Codex, or name it in your prompt in Gemini CLI) or let the agent pick it up when a task calls for it. To use it on all substantial work, add one line to your `CLAUDE.md`, `AGENTS.md` or `GEMINI.md`:

```md
At the start of substantial coding, debugging, review or research work in the main session, load the model-sommelier skill and follow its routing. Never load it inside a subagent.
```

### In T3 Code

[T3 Code](https://t3.codes) starts each provider's own agent, so both skills work in Claude, Codex and OpenCode threads once installed as above. Antigravity is the exception: T3 Code runs it with a private profile that reads global skills from `~/.gemini/config/skills` and worker profiles only from its own folder. Two things have to be in place first:

- the skills installed for your user, which needs `-g` (`npx skills add itsarvinddev/model-sommelier -g`), since the paths below are in your home folder;
- one Antigravity thread run in T3 Code, because T3 Code creates the private profile the first time one runs, and the last command reports an error until it exists.

Then link the installed skills into that folder and register the profiles:

```sh
mkdir -p ~/.gemini/config/skills
ln -s ~/.agents/skills/model-sommelier ~/.gemini/config/skills/model-sommelier
ln -s ~/.agents/skills/team-up ~/.gemini/config/skills/team-up
python3 ~/.agents/skills/model-sommelier/scripts/register.py --install --runtime antigravity --t3-code
```

The links follow `npx skills update`. Installing with `-a antigravity` works too, but it writes a separate copy that the update command left unchanged when tried.

model-sommelier's [T3 Code notes](skills/model-sommelier/references/t3-code.md) say how T3 Code spells each provider's model and effort controls.

T3 Code's own documentation covers the parts this section relies on:

- [Subagents and delegation](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md): `delegate_task`, and naming a model with `@`.
- [Antigravity](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md#skills-and-attachments): where it loads skills from. It also describes listing `~/.agents/skills` in a `skills.json` file, a route not tried here.
- [MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md): tool servers shared with every provider, and switching one off for a project.
- [Permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md): the four modes and how each provider differs.

## Supported models

| Tier | Claude | OpenAI | Gemini |
| --- | --- | --- | --- |
| `light` | Haiku 5.5 | GPT-6 Luna | Gemini 3.5 Flash-Lite |
| `standard` | Sonnet 5.5 | GPT-6.2 Sol (GPT-6.1 Terra as a cheaper option for visual work) | Gemini 4 Hydrogen |
| `strong` | Opus 5.5 | GPT-6.2 Sol at higher effort | Gemini 4 Neon |
| `frontier` | Fable 5.2 | GPT-6.2 Astra | Gemini 4 Carbon |

Model facts were checked on 2026-11-28. The sources and dates are in [source-notes.md](skills/model-sommelier/references/source-notes.md).

## Worker profiles (optional)

The skill ships three worker profiles, `economy-reader`, `economy-analyst` and `economy-worker`, in each runtime's own format. Without them the skill uses the runtime's built-in agents. To register them, run the helper from the installed skill folder:

```sh
python3 scripts/register.py --check --runtime codex
python3 scripts/register.py --install --runtime codex
```

| `--runtime` | Registers into |
| --- | --- |
| `claude-code` | `~/.claude/agents/` (and the skill folder itself, when run from a copy kept elsewhere) |
| `codex` | `~/.codex/agents/` (or `$CODEX_HOME/agents/`) |
| `gemini-cli` (always copies; Gemini CLI ignores linked files) | `~/.gemini/agents/` |
| `antigravity` | `~/.gemini/config/agents/` |
| `antigravity --t3-code` | the Antigravity profiles T3 Code keeps under `~/.t3/userdata/providers/antigravity/` |

The helper needs Python 3.9 or later and nothing else. It checks every destination first and stops at any file that differs from its own; `--force` replaces such a file and keeps a backup. With `--t3-code` that holds for each profile on its own: a profile with a conflict is left alone, the others are still handled, and the run ends with an error. `--uninstall` removes only registrations that match this skill's files, and never the skill folder it is run from. Details are in [installing.md](skills/model-sommelier/references/installing.md).

## How it is organised

```
skills/model-sommelier/
  SKILL.md                      provider-neutral routing, hand-off and escalation rules
  references/provider-*.md      one file per provider: tier map, effort names, runtime controls
  references/adding-a-provider.md
  references/t3-code.md         how T3 Code spells the controls, and what each provider's child sees
  references/routing-evals.json 68 routing scenarios for testing a change
  assets/agents/<runtime>/      worker profiles
  scripts/register.py           profile registration and bundle validation
skills/team-up/                 the second skill; see docs/team-up.md
docs/team-up.md                 team-up's guide and FAQ
```

An agent reads SKILL.md and then only the file for each provider whose models it will use, normally just the one it runs on. To add a provider, follow [adding-a-provider.md](skills/model-sommelier/references/adding-a-provider.md).

## FAQ

### Doesn't the agent already pick the right model by itself? And can't I just write these rules myself?

Mostly it does not pick. In Claude Code, Codex, Gemini CLI and Antigravity, a worker inherits the main session's model unless something says otherwise. On a top-tier main model, the worker that searches a folder runs on that same model. The exceptions are a few built-in agents that pin their own model, Gemini CLI's Auto mode and Antigravity's Orchestrator, and the skill leaves those as you set them.

And yes, you can write the rules yourself. That is what this skill is: those rules, already written for three providers and checked against each runtime. The rules were the easy part. The slow part was the behaviour each tool does not document, for example:

- Codex ignores a model or effort override unless the worker starts without the parent's history.
- Gemini CLI skips agent files that are symbolic links.
- In Antigravity, a `model` set in an agent file silently overrides the tier passed on the call.

The skill is not smarter than rules you would write. It saves you writing and testing them.

### How do I know the cheapest model is good enough for a task?

Three things keep it honest:

1. The light model never writes code or makes judgment calls. It only gets work where a mistake is easy to spot: finding files, extracting explicit facts, tagging, parsing logs. Scoped changes and review go to the standard tier, and everyday engineering, hard debugging and computer use go to the strong one.
2. Every assignment carries an acceptance check, such as a test, a build, or the exact thing to return. The coordinating agent inspects that evidence instead of trusting the answer.
3. A weak result is escalated, as the next answer describes.

This is routing by each vendor's own guidance, not a measured quality guarantee. See [Limits](#limits).

### What happens when a cheaper model gets stuck halfway through a task?

The coordinating agent works out why before changing anything:

- Missing facts, a broken tool or a weak check: fix that first. A stronger model does not help with a service that is down.
- The worker skipped steps or stopped early: raise its effort one level on the same model.
- The worker made a serious attempt and still got it wrong: move to the next model up, at a lower effort than the one that failed.

It allows one diagnosed retry or escalation of the same failing piece, then reassesses the approach instead of cycling through settings. For small leftovers the main session may simply finish the work itself.

### Does the next model get the partial work?

Yes. A worker that cannot finish reports `partial` or `blocked` along with the files it changed, the checks it actually ran and what remains, and its edits stay in the checkout. The next worker starts from that short handoff plus the files, and reruns the checks reported as passing once before it changes anything, so it has a baseline it measured itself.

It does not inherit the first worker's conversation. That is deliberate: copying a long history into a new worker costs tokens and carries over reasoning that already failed.

### Does it pick the model for me, or do I set the rules?

It picks for the workers, from the routing table in [SKILL.md](skills/model-sommelier/SKILL.md), and your rules win:

- Anything you ask for explicitly is kept, including a named model, an effort level, or "no workers".
- Your main model and effort are never switched. At most the skill recommends a change for you to make.
- Where another policy fixes a worker's model, such as a team roster, that choice stands.
- The routing table and the per-provider tier maps are plain Markdown, so you can edit them.

## Limits

- The routing rules are judgement distilled from each vendor's published guidance. The bundled routing scenarios are for testing a change to the rules; during review, an OpenAI model and a Gemini model each worked through their own provider's scenarios as they stood at the time. Nothing here has been benchmarked for savings on your workload.
- Model names, effort levels and prices change. If a model listed here is gone from your picker, the skill tells the agent to work from what the runtime actually lists.
- In Antigravity a worker is placed on a tier (`inherit`, `flash_lite`, `flash` or `pro`), not on a named model, and has no thinking level of its own. Antigravity decides which model each tier means. Its reader and analyst profiles are read-only by instruction, because the only Antigravity tool that can search files can also write.
- Gemini CLI has no per-call model control, so there a profile is the only way to put one worker on a cheaper model than the session.

## Resources

The routing rules come from each vendor's own guidance, and the runtime details from their documentation, their source where it is public, and live runs. These are the sources the skill was built from. [source-notes.md](skills/model-sommelier/references/source-notes.md) records what each one contributed and the date it was read.

Choosing a model and effort level:

- Anthropic: [Which Claude model should you build with?](https://claude.dev/blog/which-claude-model-should-you-build-with/), [A practical guide to shipping with Claude Code](https://claude.dev/blog/the-work-after-you-open-a-pr/), [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2), [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- OpenAI: [Model selection guide](https://developers.openai.com/api/docs/guides/model-selection), [Models](https://developers.openai.com/api/docs/models), [Models in ChatGPT and Codex](https://learn.chatgpt.com/docs/models?surface=app), [Prompting GPT-6.2 in Codex](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra), [Prompt engineering best practices](https://help.openai.com/en/articles/6654000-best-practices-for-prompt-engineering-with-the-openai-api)
- Google: [Models](https://aistudio.google.com/docs/models), [Choosing a model](https://aistudio.google.com/docs/choosing-a-model), [Latest model](https://aistudio.google.com/docs/latest-model)

How each runtime starts and configures a worker:

- Claude Code: [Subagents](https://code.claude.com/docs/en/sub-agents), [Model configuration](https://code.claude.com/docs/en/model-config)
- Codex: [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md)
- Gemini CLI: [Subagents](https://geminicli.com/docs/core/subagents/), [Tools reference](https://geminicli.com/docs/reference/tools/), and the [source](https://github.com/google-gemini/gemini-cli)
- Antigravity: [Custom subagents](https://antigravity.google/docs/subagents), [Models](https://antigravity.google/docs/models), [`/effort`](https://antigravity.google/docs/cli/commands/effort)

T3 Code, for running several providers from one place:

- [t3.codes](https://t3.codes), the [source](https://github.com/pingdotgg/t3code) and the [documentation index](https://github.com/pingdotgg/t3code/blob/main/docs/README.md)
- [Subagents and delegation](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md), [MCP servers and skills](https://github.com/pingdotgg/t3code/blob/main/docs/user/tools.md), [Permission modes](https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md), [Messages and context](https://github.com/pingdotgg/t3code/blob/main/docs/user/composer.md)
- Providers: [Claude](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-claude.md), [Codex](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-codex.md), [Antigravity](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md), [OpenCode](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-opencode.md)

Writing and publishing a skill:

- [Agent Skills best practices](https://agentskills.io/skill-creation/best-practices)
- [Claude skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Build skills for ChatGPT and Codex](https://learn.chatgpt.com/docs/build-skills)
- [skills.sh documentation](https://www.skills.sh/docs) and [how a skill gets listed](https://github.com/vercel-labs/skills/issues/880)

## License

MIT. See [LICENSE](LICENSE).
