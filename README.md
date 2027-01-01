# model-sommelier

Two portable agent skills help you choose models and coordinate work. Use either one alone or install both. Your current model stays in charge.

| If you want to… | Use | Try saying |
| --- | --- | --- |
| Choose a model and effort, or understand usage | [model-sommelier](skills/model-sommelier/SKILL.md) | “Which available model would you use to trace this bug across three services? Explain the trade-off.” |
| Browse workers without starting any | [team-up](docs/team-up.md) | “Team up, list the available providers, models and effort settings.” |
| Get a proposal | team-up | “Preview a team for CSV export. Stay on our included plans.” |
| Delegate automatically | team-up | “Team up and add CSV export. Check that the downloaded rows match the filter.” |
| Control the selection | team-up | “Let me pick the builder and first reviewer. Choose the rest automatically.” |

**No provider list to maintain.** The skills use the models and controls exposed by the session. A new provider can participate without a new guide or installed worker profile. In local T3 Code, both skills can recover models left off the shortlist. If two accounts expose the same ID you can select the account too.

## Install

Run the [skills CLI](https://www.skills.sh/docs) and select the skills and agents you want.

```sh
npx skills add itsarvinddev/model-sommelier
```

To select one skill directly, use the corresponding command.

```sh
npx skills add itsarvinddev/model-sommelier --skill model-sommelier
npx skills add itsarvinddev/model-sommelier --skill team-up
```

From a local checkout, `npx skills add .` uses your local files. You can also copy either complete directory under `skills/` to your runtime's skills directory. Keep its references alongside `SKILL.md`. Reload the skill list or start a fresh session.

| Runtime | Explicit invocation |
| --- | --- |
| Claude Code or Antigravity | `/model-sommelier` or `/team-up` |
| Codex | `$model-sommelier` or `$team-up` |
| Gemini CLI | Name the skill in the request. Check discovery with `/skills list`. |

For reliable activation name the skill. A host can limit automatic discovery or delegation. Without a worker tool, model-sommelier can advise and team-up can do a disclosed self-review if appropriate.

### In T3 Code

Install the skills for the provider that coordinates the work. Workers get a self-contained assignment. T3's [delegation tools](https://github.com/pingdotgg/t3code/blob/main/docs/user/subagents.md) and a provider's native agents can list different models. The [routing guide](skills/model-sommelier/references/t3-code.md) covers the distinction.

> Team up, list my T3 models by provider with their reasoning levels and defaults. Don't launch anything.

Current choices appear first. Legacy IDs stay hidden until you say **Show legacy**. An exact selection or saved pin can still use a legacy model. Simply viewing it leaves automatic selection unchanged.

When T3 shortens its list, either skill can use Python 3.9+ to [match local snapshots to the live result](skills/team-up/references/harnesses.md#expand-a-local-t3-shortlist). It labels recovered choices and reports any remaining gaps. No API keys, model calls or extra packages are needed.

To browse this machine from the checkout, use either skill's bundled helper.

```sh
python3 skills/team-up/scripts/t3_catalog.py --local
python3 skills/team-up/scripts/t3_catalog.py --local --include-legacy
```

This view lists recent snapshots of enabled, installed instances and flags provider warnings. Project permissions and workspace-specific models come from the live T3 session. See [how local discovery works](docs/team-up.md#how-t3-model-discovery-works).

For Antigravity check the [T3 skill paths](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-antigravity.md#skills-and-attachments). A project installation in `.agents/skills/` is one option. For personal installations, a private T3 profile may need `~/.gemini/config/skills/`. The [installation guide](skills/model-sommelier/references/installing.md) covers links and optional profile registration.

## Choose your team

Open roles are automatic. Request a numbered menu, name an exact model, restrict a role to one provider or save a preference. For example, if the catalog shows `lab/v3:code` on instance `studio-2`, try this.

> Team up on CSV export. Use lab/v3:code on studio-2 for the builder, let me pick a reviewer, and keep this choice for this task only.

The current request overrides saved choices. A project's `.team-up/roster.md` takes precedence over `~/.team-up/roster.md`. Use [the roster template](skills/team-up/references/roster.md#members) or ask the coordinator to save a role. A missing required choice is explained before that work starts. See [team selection, approvals and examples](docs/team-up.md#your-team).

With both skills installed, team-up owns assignments and the review budget. Model-sommelier helps fill open model and effort choices in the same session. Neither changes your main model, starts a second team or silently replaces a pin.

## Supported models

The table gives examples from the [provider research](skills/model-sommelier/references/source-notes.md), checked 2027-01-01. Availability and controls come from the current session. The linked guides explain settings and exceptions.

| Provider | For focused work | For implementation or deeper analysis |
| --- | --- | --- |
| [Claude](skills/model-sommelier/references/provider-claude.md) | Haiku for extraction | Sonnet for scoped changes, Opus for complex work, Fable for demanding long tasks within budget |
| [OpenAI](skills/model-sommelier/references/provider-openai.md) | Luna for targeted reading, Terra for focused visual interpretation | Sol for everyday engineering, Astra for difficult cross-service work and end-to-end deliverables |
| [Google](skills/model-sommelier/references/provider-gemini.md) | Flash-Lite for extraction, Helium for fast multimodal workers | Helium for everyday work, Neon for interactive investigation, Carbon for deeper asynchronous verification |
| [DeepSeek](skills/model-sommelier/references/provider-deepseek.md) | Flash for extraction or screenshots | Compare Flash and Pro for hard text tasks. Current V4 Pro lacks image input. |
| [Other providers](skills/model-sommelier/references/adding-a-provider.md) | Use verified capabilities and actual controls | Choose from applicable evidence, with missing capabilities disclosed |

A host may expose only a preset or an inherited model. Claude aliases and Antigravity tiers can resolve differently by account. A model name alone cannot establish its price, tools or quality. Model-sommelier stays on the selected provider unless you, an applicable project rule or an approved roster authorize another.

## Worker profiles (optional)

The bundled `economy-reader` extracts explicit facts, `economy-analyst` investigates without editing and `economy-worker` owns scoped implementation, research or artifacts. Each host applies settings differently. Some profiles pin a model, others inherit. A compatible built-in role can cover an assignment when a pin conflicts or the profiles are missing.

Use the helper from the installed `model-sommelier` folder only if you want these profiles. To check or register the Codex set, use the relevant command.

```sh
python3 scripts/register.py --check --runtime codex
python3 scripts/register.py --install --runtime codex
```

| Runtime option | Personal profile destination |
| --- | --- |
| `--runtime claude-code` | `~/.claude/agents/` and, where applicable, the skill itself |
| `--runtime codex` | `~/.codex/agents/` or `$CODEX_HOME/agents/` |
| `--runtime gemini-cli` | `~/.gemini/agents/` using real files |
| `--runtime antigravity` | `~/.gemini/config/agents/` |
| `--runtime antigravity --t3-code` | Existing Antigravity profiles under the T3 data directory |

The helper requires Python 3.9+. See [installation, conflict handling, backups and uninstall](skills/model-sommelier/references/installing.md) before replacing customized files. A model accessed through a configured gateway needs no separate vendor installer.

## How routing works

A small edit stays direct. For larger tasks the coordinator considers required tools, inputs, consequences and a check that can detect an incorrect result. Skipped steps can justify more effort. Missing data or a broken test environment calls for fixing those first. A failed approach needs a new hypothesis before another attempt.

A partial worker hands over changes and actual checks. The next owner re-establishes the reported passing baseline before editing. A review needs a realistic failure path and evidence. Zero findings is a valid outcome.

For work spanning several modules, the [project brief](skills/team-up/references/continuity.md) keeps the exact requirements, non-goals and integration checks together. The coordinator uses the host's reported status to distinguish technical interruptions from safety and permission stops. If the cause is unclear, it says so. A safety refusal never triggers a new model, a smaller version of the same request or a fresh session.

## Limits

- An agent may be given read-only tools or just a read-only assignment. The host controls enforcement, permissions and whether the selected model can be confirmed.
- Usage includes coordination, retries, tools and verification. The skills cannot guarantee savings, increase quota or enforce a provider's spending limit. Compare completed outcomes on your workload.
- The discovery helper reads local model metadata. The skills do not sign in to providers, change credentials or supply model access.

## Validation and sources

From the repository root, check both skill bundles, the optional runtime loaders and registration logic locally. The loader tests skip a CLI if it is absent.

Each skill ships its own copy of `scripts/t3_catalog.py` so either installation works alone. Keep the two copies identical. The catalog tests check this and use synthetic provider fixtures.

```sh
python3 -m unittest discover -s tests -v
python3 skills/model-sommelier/scripts/register.py --validate
python3 -m unittest discover -s skills/model-sommelier/scripts -p 'test*.py'
```

Check [activation](tests/activation.json) with only the skill descriptions visible. For [routing scenarios](skills/model-sommelier/references/routing-evals.json) and [team scenarios](skills/team-up/references/evals.json), give the evaluator the skill and the prompts, withholding the criteria until scoring. The commands above verify structure and discovery only. The [model research](skills/model-sommelier/references/source-notes.md) and [team research](skills/team-up/references/source-notes.md) link to the official guidance and describe what was checked.

## License

MIT. See [LICENSE](LICENSE).
