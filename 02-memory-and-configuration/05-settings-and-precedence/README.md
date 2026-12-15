# 2.5 Settings and precedence

> **Phase 2 · Memory and configuration** · Step 5 of 8
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Settings are JSON files that configure the harness: permissions, hooks, environment variables, the model and much more. Unlike `CLAUDE.md`, they are **enforced**.
- There are four scopes: **user** (`~/.claude/settings.json`), **shared project** (`.claude/settings.json`, committed), **project local** (`.claude/settings.local.json`, personal) and **managed** (set by your organization).
- **Precedence, highest first:** managed → command line (`--settings`) → project local → shared project → user. For a single value like `model`, the highest level that sets it wins.
- **Lists merge.** `permissions.allow` entries from every file are combined, not replaced. A **deny** at any level can't be undone by an allow at another.
- Change settings with `/config` (or `/config key=value`) or by editing the JSON. Most edits apply **without a restart**. `/status` shows which settings sources are loaded.

## What it is

**In plain English:** `CLAUDE.md` tells Claude *how to behave*; settings tell Claude Code *what it's allowed to do and how it runs*. Permission rules, hooks, environment variables, the default model and the session retention period all live in settings files.

From the official docs, the four scopes:

| Scope | File | Who it affects | Use it for |
| --- | --- | --- | --- |
| **User** | `~/.claude/settings.json` | You, in every project on this machine | Personal preferences: theme, editor mode, default model, your own permission rules |
| **Shared project** | `.claude/settings.json` | Everyone working in the folder; commit it so teammates get it | Team permissions, hooks, plugins, and environment variables the project needs |
| **Project local** | `.claude/settings.local.json` | You, in this one project only | Personal overrides for one project, and testing before you share |
| **Managed** | `managed-settings.json` and other managed sources | Everyone your organization deploys it to | Security policy and compliance requirements |

**Not a settings file:** `~/.claude.json` is a file Claude Code writes for itself (account details, MCP servers, trust decisions, global `/config` options). Don't edit it by hand ([2.4](../04-the-claude-directory/README.md)).

## Why it matters

Picture this. Your team commits `.claude/settings.json` that allows `pnpm test` without prompts and denies reads of `.env`. You personally allow `git push` in `~/.claude/settings.json`. Your company's managed settings turn off `bypassPermissions` mode. Which rules apply to you right now?

Without the precedence rules, configuration feels random: "I allowed it, why is it still asking?" or "I removed the setting, why is it still active?" With them, every case has a clear answer. Since settings decide what Claude may do on your machine, a clear answer matters.

## How it works

### Precedence: who wins

From the docs, highest first:

```mermaid
flowchart TD
    M["1. Managed settings<br/>(organization: nothing overrides these)"] --> C["2. Command line<br/>--settings, for one session"]
    C --> L["3. Project local<br/>.claude/settings.local.json"]
    L --> P["4. Shared project<br/>.claude/settings.json"]
    P --> U["5. User<br/>~/.claude/settings.json"]
```

> "When the same key appears in more than one place, Claude Code uses the value from the highest level that sets it."

| Example | Result |
| --- | --- |
| User sets `"model": "sonnet"`; project local sets `"model": "opus"` | `opus`: local is higher |
| The team's project file sets a hook; you don't mention hooks | The team hook runs: nothing higher replaced it |
| Your organization sets a key in managed settings | It applies: *"Nothing in your own settings files or `--settings` overrides a managed key."* |
| You start with `claude --settings '{"model": "claude-opus-5-5"}'` | That model for this session only, above your files and below managed |

### Lists merge, and deny always wins

> "When you set the same list key, such as `permissions.allow`, in more than one file, Claude Code combines the lists instead of picking one."

So if the team allows `Bash(pnpm test *)` and you allow `Bash(git status)`, both apply. For permissions there's one more rule, from the Permission rules docs: *"If a tool is denied at any level, no other level can allow it."* A deny in your user settings blocks an allow in the project file, and vice versa. Step [2.7](../07-permission-rules/README.md) covers rules in detail.

A few keys are exceptions to list merging (for example `fallbackModel` and `availableModels`). And a few security keys count even from a lower level when they're *more restrictive*, e.g. `permissions.blockReadsOutsideWorkingDirectories: true` from any scope. The settings page lists these.

### What you can set

The full list has about 200 keys (see [All settings](https://code.claude.com/docs/en/settings-reference.md)). The ones you'll use first, with descriptions from the settings reference:

| Key | What it does |
| --- | --- |
| `permissions.allow` / `ask` / `deny` | "Approve listed tool uses without a prompt" / prompt for them / "Block listed tool uses, including reads of files that hold secrets" |
| `permissions.defaultMode` | "Set the default permission mode for new sessions" ([2.6](../06-permission-modes/README.md)) |
| `permissions.additionalDirectories` | "Give Claude file access to directories outside the current one" |
| `model` | "Change the model Claude Code starts with" |
| `env` | "Set environment variables for every session and its subprocesses" |
| `hooks` | "Run your own commands as hooks at points in Claude Code's lifecycle" (Phase 6) |
| `cleanupPeriodDays` | "Choose how many days Claude Code keeps transcripts before deleting them" |
| `outputStyle` | Change Claude's role, tone and output format (Phase 3) |
| `attribution` | "Customize the attribution Claude Code adds to commits and pull requests" |
| `sandbox` | Bash sandboxing ([2.8](../08-sandboxing/README.md)) |

**Editor help:** add this line at the top of a settings file to get autocomplete and validation in VS Code, Cursor and other JSON-schema editors:

```json
"$schema": "https://json.schemastore.org/claude-code-settings.json"
```

### Changing settings

| Method | What it does |
| --- | --- |
| `/config` → **Config** tab | Interactive menu; writes most options to `~/.claude/settings.json` |
| `/config key=value` | Set a value directly, e.g. `/config verbose=true` |
| Edit the JSON file | Full control. Settings are **strict JSON**: *"a `//` comment or a trailing comma is a syntax error."* |
| `claude --settings <file-or-json>` | Settings for one session only |
| `/permissions` | Manage allow, ask and deny rules ([2.7](../07-permission-rules/README.md)) |

**When changes apply:** *"Claude Code watches your settings files and reloads them when they change, so it applies most edits to the running session without a restart, including edits to `permissions`, `hooks`, and credential helpers."* Exceptions: `model` and effort are read at session start, so use `/model` and `/effort` to change them mid-session.

### Checking what loaded

- **`/status`:** the Status tab includes a `Setting sources` line listing the sources in use, such as `User settings` or `Project local settings`.
- **`claude doctor`:** lists settings entries Claude Code rejected.
- **Broken files:** invalid JSON produces a **Settings Error** and the whole file is skipped at startup. A bad value produces a **Settings Warning** and only that entry is skipped.

### Managed settings (organizations)

Companies deploy managed settings through a file (on Linux, `/etc/claude-code/managed-settings.json`), MDM profiles, the Windows registry, or server-managed settings from the admin console. You can't override them. A typical managed file from the docs:

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./secrets/**)"
    ],
    "disableBypassPermissionsMode": "disable"
  },
  "allowManagedPermissionRulesOnly": true
}
```

If something you configured has no effect at work, check `/status` for managed sources first.

## Hands-on example

Use your practice project. A complete team example is in [examples/settings.json](examples/settings.json).

**1. Create a shared project settings file.** Adapt the example to your project's commands:

```bash
mkdir -p .claude
cp <path-to-playbook>/02-memory-and-configuration/05-settings-and-precedence/examples/settings.json .claude/settings.json
```

Change the `pnpm` commands to your real test, typecheck and lint commands.

**2. Validate the JSON.**

```bash
python3 -m json.tool .claude/settings.json > /dev/null && echo "valid JSON"
```

**3. Check it loaded.** Start `claude` and run:

```text
/status
```

**What you should see:** a `Setting sources` line that includes the project settings.

**4. See it work.** Ask Claude to run your tests. It should run without a permission prompt, because of the `allow` rule. Then ask it to read `.env` (create a fake one first: `echo "KEY=fake" > .env`). It should be blocked by the `deny` rule.

**5. See precedence.** Set a personal value that the project doesn't set:

```text
/config verbose=true
```

Then check `git status`: the project's files didn't change. `/config` writes to your **user-level** files (most options go to `~/.claude/settings.json`; some global options go to `~/.claude.json`), not to the shared project file. Set it back with `/config verbose=false`.

**6. See merging.** Add a personal allow rule in `.claude/settings.local.json`:

```json
{
  "permissions": {
    "allow": ["Bash(git status)"]
  }
}
```

Run `/permissions`: you'll see rules from **both** files, each labelled with the file it came from. Commit `.claude/settings.json`; make sure `.claude/settings.local.json` and `.env` are gitignored.

## Use cases

| Situation | Where to put it |
| --- | --- |
| Team-wide: allow the test command, deny secrets | `.claude/settings.json` (commit) |
| Your personal default model and theme | `~/.claude/settings.json` |
| Try a new hook before sharing it with the team | `.claude/settings.local.json` |
| An environment variable every session in this project needs | `env` in `.claude/settings.json` |
| One experiment with different settings | `claude --settings '<json>'` |
| A company security rule nobody may change | Managed settings (your admin) |

## Common mistakes

- **Comments or trailing commas in settings JSON** → a Settings Error, and the whole file is skipped. **Fix:** strict JSON only; validate with `python3 -m json.tool`.
- **Expecting a project allow to override a user deny** → deny at any level wins. **Fix:** remove the deny where it was set, if it really should be allowed.
- **Editing `~/.claude.json` by hand** → it's Claude Code's own state file. **Fix:** use `/config`.
- **Changing `model` in a file mid-session and expecting it to switch** → it's read at session start. **Fix:** use `/model`.
- **Committing `.claude/settings.local.json`** → personal rules reach the team. **Fix:** keep it gitignored (Claude Code does this when it creates the file; do it yourself if you created it by hand).

## Senior-engineer tips

- **Put the guarantees in the shared project file.** Secret-file denies and the team's safe-command allows belong in `.claude/settings.json`, where every clone gets them and changes are reviewed in PRs.
- **Use project local as a staging area.** Try new rules and hooks there first, then promote them to the shared file.
- **Keep allow lists narrow.** `Bash(pnpm test *)` is fine; `Bash(*)` gives away the whole shell. Lists merge, so every broad allow anywhere affects everyone who has that file.
- **Check `/status` before debugging.** Half of "my setting doesn't work" problems are a different source winning, or a file being skipped because of a JSON error.
- **Add the `$schema` line.** Editor validation catches typos in keys before they silently do nothing.

## Try it yourself

- [ ] Create `.claude/settings.json` for your practice project with at least one allow and one deny rule, and commit it. *(done when: `/status` lists it and the rules work)*
- [ ] Put the same key with different values in user and project local settings, and predict which wins. *(done when: your prediction matched)*
- [ ] Break the JSON on purpose (add a trailing comma), start a session, and find the error. Then fix it. *(done when: you've seen how a broken file is reported)*
- [ ] Add the `$schema` line and check that your editor autocompletes keys. *(done when: autocomplete works)*

## Check your understanding

1. List the settings scopes from highest to lowest precedence.
2. The user file sets `"model": "sonnet"`, the shared project file sets `"model": "opus"`. Which is used?
3. The team allows `Bash(npm run *)`; your user settings deny `Bash(npm run deploy)`. Can Claude run `npm run deploy` without asking?
4. Do you need to restart Claude Code after editing `permissions` in a settings file?
5. What's the difference between `.claude/settings.json` and `~/.claude.json`?

<details>
<summary>Answers</summary>

1. Managed → command line (`--settings`) → project local → shared project → user.
2. `opus`: shared project is higher than user.
3. No. A deny at any level wins; no other level can allow it.
4. No. Claude Code watches the files and applies most edits, including `permissions` and `hooks`, to the running session. `model` and effort are exceptions.
5. `.claude/settings.json` is the team's shared project settings file, which you write and commit. `~/.claude.json` is Claude Code's own state file (account, MCP servers, trust decisions, global config), which you don't edit by hand.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `~/.claude/settings.json` | User settings (all projects) |
| `.claude/settings.json` | Shared project settings (commit) |
| `.claude/settings.local.json` | Personal project settings (don't commit) |
| `/etc/claude-code/managed-settings.json` | Managed settings on Linux |
| `claude --settings <file-or-json>` | One-session settings |
| `/config`, `/config key=value` | Change settings |
| `/status` → `Setting sources` | See which files loaded |
| `claude doctor` | List rejected settings entries |
| `"$schema": "https://json.schemastore.org/claude-code-settings.json"` | Editor autocomplete and validation |
| Precedence | Managed → CLI → local → project → user |
| Lists | Merge across files; a deny anywhere wins |

## Sources

**Official docs:**

- [Settings files and precedence](https://code.claude.com/docs/en/settings.md): scopes, precedence, list merging, changing settings, when edits take effect, confirming what loaded
- [Example settings files](https://code.claude.com/docs/en/settings-example.md): team settings example
- [All settings](https://code.claude.com/docs/en/settings-reference.md): key descriptions
- [Managed settings](https://code.claude.com/docs/en/managed-settings.md): managed locations and example
- [Configure permissions](https://code.claude.com/docs/en/permissions.md): "denied at any level"

**Video companion (Udemy):** lecture 78 (Mastering the .claude Directory).

---

[⬅ The .claude directory](../04-the-claude-directory/README.md) · [⬆ Phase 2](../README.md) · [Permission modes ➡](../06-permission-modes/README.md)
