# Installing the skill and registering worker profiles

Read when the user asks to install, register, check, update or remove this skill or its worker profiles. Every mutating command here changes the user's agent configuration, so run one only when they ask. Runtime paths vary by version. Antigravity and T3 discovery documentation checked 2027-01-01.

## The skill folder

The skill is one folder. The skills CLI (`npx skills add`) or a runtime's own installer places it; copying the folder by hand works too.

| Runtime | Personal | Project |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/model-sommelier` | `<repo>/.claude/skills/model-sommelier` |
| Codex | `~/.agents/skills/model-sommelier` | `<repo>/.agents/skills/model-sommelier` |
| Gemini CLI | `~/.gemini/skills/model-sommelier` or `~/.agents/skills/model-sommelier` | `<repo>/.gemini/skills/model-sommelier` or `<repo>/.agents/skills/model-sommelier` |
| Antigravity | `~/.gemini/config/skills/model-sommelier` (recent versions also read `~/.agents/skills/`) | `<repo>/.agents/skills/model-sommelier` |
| Antigravity inside T3 Code | `~/.gemini/config/skills/model-sommelier` or `~/.gemini/antigravity-cli/skills/model-sommelier` | `<repo>/.agents/skills/model-sommelier` or `<repo>/.gemini/skills/model-sommelier` |

After installing, restart or reload the runtime (`/skills reload` in Gemini CLI; Antigravity rereads skills each turn, but Antigravity CLI needs `/skills reload` or a new conversation before `/model-sommelier` appears as a command). Invoke the skill by name for reliable activation: `/model-sommelier` in Claude Code and Antigravity, `$model-sommelier` or `/skills` in Codex. Gemini CLI has no slash command per skill: name the skill in the prompt, and it asks for consent the first time it activates one.

[Antigravity discovery](https://antigravity.google/docs/customization-discovery/) varies between the CLI and app. Check for a stale higher-priority copy before reinstalling. For automatic use on substantial work, the user can tell the coordinator to load this skill in project instructions and keep workers out of routing.

[T3 Code's Antigravity documentation](https://t3.codes/docs/providers-antigravity#skills-and-attachments) loads project skills from `.gemini/skills`, `.agents/skills`, then `.agent/skills`. T3 can use a separate profile for each instance under `~/.t3/userdata/providers/antigravity/`. Check the active profile’s skill directories before adding links. If an installed skill is missing in T3 Code, check [`disabledSkills`](https://t3.codes/docs/tools#skills) in `settings.json` (or per-project overrides) and run **Restart agent session** from the command palette. For a shared installation on POSIX, confirm the source exists and the destination is unused. Substitute `team-up` for the other skill.

```sh
mkdir -p ~/.gemini/config/skills
ln -s ~/.agents/skills/model-sommelier ~/.gemini/config/skills/model-sommelier
```

## Worker profiles

The profiles are optional. Without them the skill falls back to built-in agents, as each provider file describes. `scripts/register.py` registers the three `economy-*` profiles for one runtime:

| `--runtime` | Profiles | Personal destination | Project destination |
| --- | --- | --- | --- |
| `claude-code` (default) | `assets/agents/claude-code/*.md` | `~/.claude/agents/` | `<repo>/.claude/agents/` |
| `codex` | `assets/agents/codex/*.toml` | `~/.codex/agents/` (or `$CODEX_HOME/agents/`) | `<repo>/.codex/agents/` |
| `gemini-cli` | `assets/agents/gemini-cli/*.md` | `~/.gemini/agents/` | `<repo>/.gemini/agents/` |
| `antigravity` | `assets/agents/antigravity/*.md` | `~/.gemini/config/agents/` | `<repo>/.agents/agents/` |
| `antigravity --t3-code` | `assets/agents/antigravity/*.md` | `agents/` in every Antigravity profile T3 Code keeps | not applicable |

Run from the skill folder:

```sh
python3 scripts/register.py --check --runtime codex
python3 scripts/register.py --install --runtime codex
python3 scripts/register.py --uninstall --runtime codex
python3 scripts/register.py --install --runtime antigravity --t3-code
python3 scripts/register.py --validate --json
```

For `claude-code` the helper also registers the skill folder itself under `skills/model-sommelier` when it is run from a copy kept elsewhere. Run from the installed skill folder (including a linked `~/.claude/skills/model-sommelier`), it sees the skill is already in place and handles the profiles only; pass `--agents-only` when running from another shared location such as `~/.agents/skills/model-sommelier` so `--install` and `--uninstall` leave `npx skills`'s link intact. The other runtimes register profiles only. Gemini CLI loads project-scope agents only in a trusted folder and after the user acknowledges them. In Antigravity, `agy agents` lists only agents that can act as the main agent, so the three profiles do not appear there even when they are registered and usable.

The profiles in `~/.gemini/config/agents/` are not loaded by Antigravity inside T3 Code, because of the private profile described above. `--runtime antigravity --t3-code` runs the same check, install or uninstall on `config/agents` in each of those profiles (`--t3-dir` names T3 Code's data directory when it is not `~/.t3/userdata`). T3 Code creates a profile the first time an Antigravity thread runs; before that, install reports that there is nothing to register into. Someone who uses Antigravity both ways registers twice, once with the flag and once without. Run the helper from the installed skill folder, so the links point at a copy that stays in place.

By default each registration is a symbolic link to the file in the skill folder, so the profiles follow a skill update. Gemini CLI does not load linked agent files, so for `gemini-cli` the helper always writes copies, refuses `--relative`, and `--check` reports a link as a conflict that a plain `--install` repairs. Pass `--copy` to write real files instead, which is the safer choice for a project installation that is committed (`--install --scope project --project-dir /path/to/repo --copy`) or for a runtime that does not follow links. Use `--relative` only when the linked source will remain available. `--codex-dir`, `--gemini-dir`, `--antigravity-dir` and `--claude-dir` point the helper at a different base directory. Consult `--help` for the full set of modes. The helper does not commit or publish anything.

## Safety rules of the helper

`--check` is read-only and reports what is registered; it does not run the layout checks that install and uninstall do, so a mutating command can still refuse a layout `--check` accepts. Install and uninstall preflight all destinations and parents of one target (with `--t3-code`, each profile is a target of its own, so one profile's conflict leaves that profile untouched, does not stop the others, and makes the run exit nonzero), reject source and destination overlap and symlinked component directories, and serialize cooperating helper processes with a lock. Materialized-copy checks compare bytes and reject internal links and special files. A changed copy is a conflict, including after a source upgrade; it is not automatically overwritten or removed. So after a skill update, refresh copied registrations (every Gemini CLI install, and any `--copy` install) with `--install --force`, which keeps the old files in a backup directory. Matching content identifies a removable copy, not cryptographic proof of who installed it.

Do not bypass a destination conflict merely to make a check pass; preserve unrelated files and investigate first. Replacements are staged before changes, and normal operation failures roll back prior replacements. `--force` still refuses unsafe layouts; conflicts it replaces or removes are retained under a private `.model-sommelier-backup-*` directory with `restore-map.json`. The helper never prunes those backups. Uninstall removes only this skill's registrations and leaves unrelated agents and activation instructions alone. It does not depend on the source bundle's current contents, except that a copied registration it can no longer match to the source needs `--force`. One limit remains: if a profile file has been deleted from the source bundle, the helper cannot tell whether the registered one is its own and refuses to remove any of the set, even with `--force`; delete those registrations by hand. The helper never registers a skill folder over itself: run from the installed skill folder, install and uninstall handle only the profiles and say so in a note, and the skill folder stays where it is. Remove the folder itself with the tool that installed it (`npx skills remove`) or by hand. For a project installation, add `.model-sommelier-backup-*` to `.gitignore`, because backups are written inside the project's configuration directory. Uninstall can leave empty `agents` and `skills` directories behind.

A process crash or rollback failure can leave `.model-sommelier-stage-*` recovery files and `.model-sommelier.lock`. Do not delete them automatically or steal an active lock. Confirm no helper is running, inspect the recovery map and saved entries, then recover deliberately. The transaction protects against ordinary operation errors; it is not a sandbox against a process concurrently modifying configuration as the same user.

`--validate` checks SKILL.md frontmatter, every runtime's profile files, that every local Markdown link points at an existing file (it does not check `#anchor` fragments), and the routing JSON structure. When the Claude Code CLI is installed it also runs `claude plugin validate --strict` on a temporary plugin containing the skill and Claude Code profiles. The helper checks that the CLI discovers the skill and all three agents when its report includes component discovery. Missing components fail validation. Older reports without discovery and a missing CLI produce warnings. This local check does not launch a worker. Validation does **not** execute the routing scenarios or measure savings. The helper runs on Python 3.9 or later. Before 3.11 it reads the Codex TOML profiles with a small built-in parser that covers the bundled files but not every TOML feature (multi-line arrays, for example); a profile edited to use those needs Python 3.11 or later. Install applies the same profile rules as `--validate`. From the skill folder, run the filesystem regressions with `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_register.py' -v`.
