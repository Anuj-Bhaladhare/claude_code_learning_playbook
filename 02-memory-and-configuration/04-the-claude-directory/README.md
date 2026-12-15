# 2.4 The .claude directory

> **Phase 2 · Memory and configuration** · Step 4 of 8
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code reads configuration from two places: the project's **`.claude/`** folder (plus a few root files like `CLAUDE.md` and `.mcp.json`) and your personal **`~/.claude/`** folder (plus `~/.claude.json`).
- **Project files are for the team**: commit them. These include `.claude/settings.json`, `.claude/rules/`, `.claude/skills/`, `.claude/agents/` and `.mcp.json`.
- **Personal files stay out of git**: `.claude/settings.local.json` (Claude Code gitignores it when it saves a setting there) and `CLAUDE.local.md` (you gitignore it yourself).
- `~/.claude/` also holds **application data** Claude Code writes itself: transcripts, checkpoint snapshots, memory, caches. Most of it is cleaned up after `cleanupPeriodDays` (default 30). It's **plaintext**, so treat it as sensitive.
- Pick the file by purpose: instructions go in `CLAUDE.md`; enforced permissions and hooks in `settings.json`; reusable workflows in skills; specialist helpers in agents; external tools in `.mcp.json`.

## What it is

**In plain English:** `.claude/` is Claude Code's configuration folder, like `.vscode/` for VS Code or `.github/` for GitHub. There's one in your project for team-shared setup, and one in your home folder for your personal setup and for data Claude Code keeps about your sessions.

You've already met several pieces: `CLAUDE.md` ([2.1](../01-claude-md/README.md)), rules and `CLAUDE.local.md` ([2.2](../02-imports-rules-and-local-files/README.md)), auto memory ([2.3](../03-auto-memory/README.md)), and transcripts and checkpoints (Phase 1). This step is the **map** that puts them all in one picture.

## Why it matters

Without a map, configuration goes wrong in predictable ways:

- **Personal settings get committed:** your `settings.local.json` with your own permission rules ends up in a teammate's checkout.
- **Team setup isn't committed:** your carefully written skills live only in `~/.claude/skills/`, so nobody else gets them.
- **Something "doesn't work",** but it's a user-level file overriding what you expected, or the setting is in a file Claude Code never reads.
- **Sensitive data is spread around:** transcripts that include file contents and command output sit in `~/.claude/projects/` for a month, and nobody on the team knows.

Knowing what lives where, who it's for and what to commit prevents all four.

## How it works

### Project scope: in your repository

| Path | Purpose | Commit? | Loads |
| --- | --- | --- | --- |
| `CLAUDE.md` (root) | Project instructions | Yes | Session start |
| `.mcp.json` (root) | Team-shared MCP servers (Phase 6) | Yes | Approved servers at session start |
| `.worktreeinclude` (root) | Gitignored files (e.g. `.env`) to copy into new worktrees (Phase 7) | Yes | When a worktree is created |
| `.claude/settings.json` | Permissions, hooks, env, model defaults. **Enforced**, unlike `CLAUDE.md` | Yes | Session start |
| `.claude/settings.local.json` | Your personal settings for this project | **No** | Session start |
| `.claude/rules/` | Topic rule files, optionally path-scoped | Yes | Start, or on matching files |
| `.claude/skills/<name>/SKILL.md` | Skills, run as `/name` or picked by Claude (Phase 6) | Yes | When used |
| `.claude/commands/` | Older single-file commands; the docs recommend skills for new work | Yes | When used |
| `.claude/agents/` | Subagent definitions (Phase 7) | Yes | When invoked |
| `.claude/output-styles/` | Output styles (Phase 3) | Yes | Startup |
| `.claude/workflows/` | Dynamic workflow scripts (Phase 7) | Yes | Startup, when workflows are on |
| `.claude/agent-memory/` | Memory for subagents with project memory (Phase 7) | Yes, per the docs | With the subagent |
| `CLAUDE.local.md` (root) | Your private project notes | **No** (gitignore it yourself) | Session start |

The docs' summary: *"If you use git, commit most of these files to share them, and keep personal ones such as `settings.local.json` out of your commits."*

### User scope: in your home folder

These apply to **every project** on your machine:

| Path | Purpose |
| --- | --- |
| `~/.claude.json` | App state: account details, per-project trust decisions, personal MCP servers, UI toggles. Claude Code writes it when you change a global `/config` option or trust a folder. |
| `~/.claude/CLAUDE.md` | Your instructions for all projects |
| `~/.claude/settings.json` | Your settings for all projects (same format as project settings) |
| `~/.claude/rules/`, `skills/`, `agents/`, `commands/`, `output-styles/`, `workflows/` | Personal versions of the project folders |
| `~/.claude/keybindings.json` | Custom shortcuts (open with `/keybindings`) |
| `~/.claude/themes/` | Custom colour themes |
| `~/.claude/projects/<project>/memory/` | Auto memory ([2.3](../03-auto-memory/README.md)) |
| `~/.claude/plugins/` | Installed plugins; manage them with `claude plugin` commands (Phase 6) |

There's also an organization level, **managed settings** (`managed-settings.json` in a system location). Your files can't override it. Step [2.5](../05-settings-and-precedence/README.md) covers which settings file wins.

### Choose the right file

From the docs' "Choose the right file" table:

| You want to | Use |
| --- | --- |
| Give project context and conventions | `CLAUDE.md` |
| Allow or block tool calls | `settings.json` → `permissions` or `hooks` |
| Run a script before or after tool calls | `settings.json` → `hooks` |
| Set environment variables for sessions | `settings.json` → `env` |
| Keep personal overrides out of git | `settings.local.json` |
| Add a `/name` prompt or capability | `skills/<name>/SKILL.md` |
| Add a specialized subagent | `agents/*.md` |
| Connect external tools over MCP | `.mcp.json` |
| Change how responses are formatted | `output-styles/*.md` |

Notice the split from [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md): `CLAUDE.md` and rules are **guidance**; `settings.json` permissions and hooks are **enforced**.

### Application data: what Claude Code keeps in `~/.claude/`

Claude Code writes data about your sessions. You don't configure these files, but you should know they exist.

| Kind | Examples | Kept |
| --- | --- | --- |
| **Cleaned up automatically** after `cleanupPeriodDays` (default 30) | `projects/<project>/<session>.jsonl` (transcripts), `file-history/` (checkpoint snapshots), `plans/`, `debug/`, `paste-cache/`, `image-cache/`, `shell-snapshots/`, `backups/` | ~30 days |
| **Kept until you delete them** | `history.jsonl` (your prompt history for `Up` and `Ctrl+R`), `stats-cache.json` (totals for `/usage`) | Indefinitely |
| **Memory** | `projects/<project>/memory/` | Not deleted by the clean-up |
| **Credentials** | `.credentials.json` (Linux, Windows) | Keep it |

**This data is plaintext.** Transcripts include file contents, command output, pasted text and any `CLAUDE.md` that loaded. The docs suggest ways to reduce exposure:
- lower `cleanupPeriodDays`;
- set `CLAUDE_CODE_SKIP_PROMPT_HISTORY`;
- use permission rules to deny reads of credential files.

**Deleting data for a project:** `claude purge <path>` deletes one project's stored state. It shows a plan first; `--dry-run` only previews it. Don't delete `~/.claude.json`, `~/.claude/settings.json` or `~/.claude/plugins/` by hand.

**Session scratchpad:** Claude also gets a per-session temporary directory for scratch files, outside your project (on Linux, `/tmp/claude-<uid>/`). Move anything worth keeping into the project.

## Hands-on example

**1. Look at your personal folder.**

```bash
ls -la ~/.claude/
ls ~/.claude/projects/ | head
```

Find the folder for your practice project in `projects/`. Look inside and you'll see `.jsonl` transcripts and, if auto memory saved anything, a `memory/` folder.

**2. Look at your project folder.**

```bash
cd ~/code/your-practice-project
ls -la .claude/ 2>/dev/null; ls CLAUDE.md CLAUDE.local.md .mcp.json 2>/dev/null
```

You should see the `CLAUDE.md`, `.claude/rules/` and `CLAUDE.local.md` from steps 2.1 and 2.2.

**3. Check what's committed and what's ignored.**

```bash
git status --short
git check-ignore -v CLAUDE.local.md .claude/settings.local.json
```

**What you should see:** `CLAUDE.local.md` is ignored by your `.gitignore` rule from 2.2. If `.claude/settings.local.json` doesn't exist yet, `git check-ignore` prints nothing for it. Claude Code adds the ignore entry when it first saves a setting there. If you create it by hand, add `.claude/settings.local.json` to `.gitignore` yourself.

**4. Ask Claude to explain your setup.**

```text
Look at this project's .claude folder, CLAUDE.md and any CLAUDE.local.md. For each file, tell me
whether it's shared with the team or personal, and whether it should be committed.
```

Compare its answer with the tables above.

**5. Preview a clean-up, without deleting anything.**

```bash
claude purge ~/code/your-practice-project --dry-run
```

**What you should see:** a plan of what would be deleted for this project (transcripts and related state). Nothing is deleted with `--dry-run`.

## Use cases

| Situation | Where it goes |
| --- | --- |
| Allow `npm test` without prompts, for the whole team | `.claude/settings.json` (commit) |
| Allow a command only you use | `.claude/settings.local.json` (personal) |
| A `/deploy-staging` workflow the team shares | `.claude/skills/deploy-staging/SKILL.md` (commit) |
| A personal `/standup` helper you use everywhere | `~/.claude/skills/standup/SKILL.md` |
| A team database connection over MCP | `.mcp.json` (commit; no secrets in it) |
| You want transcripts kept only a week | `cleanupPeriodDays: 7` in `~/.claude/settings.json` |
| Removing all stored data for a finished client project | `claude purge <path>` |

## Common mistakes

- **Committing personal files** → your local permissions or notes reach the whole team. **Fix:** keep `settings.local.json` and `CLAUDE.local.md` out of git, and check `git status` before committing.
- **Keeping team setup only in `~/.claude/`** → it works for you and nobody else. **Fix:** move shared skills, agents and settings into the project's `.claude/`.
- **Putting enforcement in `CLAUDE.md`** → it's guidance only. **Fix:** permissions and hooks go in `settings.json`.
- **Hand-editing or deleting state files** (`~/.claude.json`, `plugins/`) → broken configuration. **Fix:** use `/config`, `claude plugin` commands and `claude purge`.
- **Forgetting that transcripts are plaintext** → secrets from a `.env` Claude read sit on disk for weeks. **Fix:** deny reads of secret files ([2.7](../07-permission-rules/README.md)) and keep retention short where needed.

## Senior-engineer tips

- **Review `.claude/` changes in PRs.** It's executable team configuration: a hook runs commands, a permission rule changes what Claude can do. Treat it like CI config.
- **Start project-level, move to user-level deliberately.** Put new skills and agents in the project first; promote them to `~/.claude/` once you want them everywhere (or package them as a plugin, Phase 6).
- **Write a short `.claude/` section in your README** for teammates: what's there, what's personal, how to add their own local settings.
- **Decide on data retention per project.** For sensitive work, set a shorter `cleanupPeriodDays` and `claude purge` when the engagement ends.
- **Use the map when debugging.** "Is this setting in the right file, at the right scope?" solves most "it doesn't work" configuration problems. Step [2.5](../05-settings-and-precedence/README.md) adds the precedence rules.

## Try it yourself

- [ ] List your project's and home folder's Claude files, and label each one: team or personal, committed or not. *(done when: the list is in `NOTES.md`)*
- [ ] Make sure `CLAUDE.local.md` and `.claude/settings.local.json` are gitignored in your practice project. *(done when: `git check-ignore` confirms both, or you've added the entries)*
- [ ] Find your practice project's transcripts in `~/.claude/projects/` and open one `.jsonl` file. *(done when: you've seen that it contains file contents and command output)*
- [ ] Run `claude purge <project> --dry-run`. *(done when: you've read the plan, without deleting anything)*

## Check your understanding

1. What's the difference between `.claude/settings.json` and `.claude/settings.local.json`?
2. Which of these should you commit: `.claude/rules/api.md`, `CLAUDE.local.md`, `.mcp.json`, `.claude/settings.local.json`?
3. Where do you put a skill you want in every project on your machine?
4. What's in a transcript, and why does that matter?
5. Which data does the 30-day clean-up remove, and which does it keep?

<details>
<summary>Answers</summary>

1. `settings.json` holds team-shared project settings and is committed; `settings.local.json` holds your personal project settings and stays out of git (Claude Code gitignores it when it saves a setting there).
2. Commit `.claude/rules/api.md` and `.mcp.json`. Don't commit `CLAUDE.local.md` or `.claude/settings.local.json`.
3. `~/.claude/skills/<name>/SKILL.md`.
4. File contents Claude read, command output, pasted text and loaded `CLAUDE.md` files, all in plaintext. Secrets Claude saw can sit on disk until clean-up.
5. It removes transcripts, checkpoint snapshots, plans, debug logs, caches and similar session data. It keeps prompt history, usage stats, auto memory and credentials.

</details>

## Quick reference

| Item | Scope | Commit? |
| --- | --- | --- |
| `CLAUDE.md` | Project | Yes |
| `CLAUDE.local.md` | Project, personal | No (gitignore yourself) |
| `.claude/settings.json` | Project | Yes |
| `.claude/settings.local.json` | Project, personal | No |
| `.claude/rules/`, `skills/`, `agents/` | Project | Yes |
| `.mcp.json` | Project | Yes |
| `~/.claude/CLAUDE.md`, `settings.json`, `skills/`… | User (all projects) | n/a |
| `~/.claude.json` | User app state | n/a (don't delete) |
| `~/.claude/projects/` | Transcripts and memory | n/a (plaintext) |
| `cleanupPeriodDays` | How long session data is kept (default 30) | |
| `claude purge <path> [--dry-run]` | Delete a project's stored state | |

## Sources

**Official docs:**

- [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory.md): directory locations, file reference, choose the right file, application data, plaintext storage, `claude purge`
- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): memory and `CLAUDE.local.md` locations
- [Manage sessions](https://code.claude.com/docs/en/sessions.md): transcript location and retention

**Video companion (Udemy):** lectures 78 (Mastering the .claude Directory) and 79 (Mastering the Claude Folder Structure).

---

[⬅ Auto memory](../03-auto-memory/README.md) · [⬆ Phase 2](../README.md) · [Settings and precedence ➡](../05-settings-and-precedence/README.md)
