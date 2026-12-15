# Phase 2 — Memory and configuration

> **Status:** ✅ Written · **Time:** Week 2 · **Video companion (Udemy):** 77–80

## Goal

Give your project a short, useful `CLAUDE.md`, scoped rules, sensible permissions, and secrets Claude can't read. By the end of week 2, every session starts with the facts it needs, follows team conventions where they apply, runs routine commands without nagging you, and can't touch what it must never touch.

## Why this phase matters

Phase 1 made you fluent in a single session. This phase makes your setup **persistent and safe across sessions and teammates**. It fixes two of the four causes of a bad session from [0.5](../00-how-claude-code-works/05-why-sessions-go-wrong/README.md):

- **Missing information:** fixed with `CLAUDE.md`, rules and memory.
- **Unenforced rules:** fixed with settings, permission rules and the sandbox.

People who skip it repeat the same corrections every day, and either drown in permission prompts or turn on a mode they don't understand.

## Before you start

- Finish [Phase 1](../01-install-interfaces-sessions/README.md).
- Have your practice project in git with a clean working tree, and know its exact test, lint and typecheck commands.
- Keep your three Phase 0 never-rules handy: you'll turn some of them into permission rules in step 2.7.
- On Linux or WSL2, be able to run `sudo apt-get install` for step 2.8.

## Big picture

```mermaid
flowchart LR
    subgraph G["Guidance: the model reads it"]
        S1["2.1 CLAUDE.md"] --> S2["2.2 Imports, rules,<br/>local files"] --> S3["2.3 Auto memory"]
    end
    subgraph E["Enforcement: the harness applies it"]
        S5["2.5 Settings and<br/>precedence"] --> S6["2.6 Permission<br/>modes"] --> S7["2.7 Permission<br/>rules"] --> S8["2.8 Sandbox"]
    end
    S3 --> S4["2.4 The .claude<br/>directory (the map)"] --> S5
```

Steps 2.1–2.3 are **guidance** that Claude reads. Step 2.4 is the **map** of where everything lives. Steps 2.5–2.8 are **enforcement** that the harness and the operating system apply. This is the deterministic vs model-followed split from [0.4](../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md), made concrete.

## Key ideas

- **`CLAUDE.md` holds what Claude can't learn from the code.** That means exact commands, misleading code, decisions and repeated corrections, kept under 200 lines. Everything else is noise that costs context.
- **Scope what you can.** Path-scoped rules, user vs project vs local files, and personal notes outside git keep each session's context small and relevant.
- **Settings are enforced; precedence is predictable.** Managed → command line → local → project → user. Lists merge, and a deny at any level wins.
- **Choose the permission mode per task.** Auto mode reduces prompts but "does not guarantee safety"; `bypassPermissions` belongs only in isolated environments.
- **Rules match text; the sandbox limits behaviour.** A deny rule stops the obvious path. The sandbox stops scripts and shell tricks. Neither replaces a container for real isolation.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [CLAUDE.md: project memory](01-claude-md/README.md) | ✅ Written |
| 2 | [Imports, scoped rules and local files](02-imports-rules-and-local-files/README.md) | ✅ Written |
| 3 | [Auto memory](03-auto-memory/README.md) | ✅ Written |
| 4 | [The .claude directory](04-the-claude-directory/README.md) | ✅ Written |
| 5 | [Settings and precedence](05-settings-and-precedence/README.md) | ✅ Written |
| 6 | [Permission modes](06-permission-modes/README.md) | ✅ Written |
| 7 | [Permission rules](07-permission-rules/README.md) | ✅ Written |
| 8 | [Bash sandboxing](08-sandboxing/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Write a `CLAUDE.md` under 40 lines and confirm it loaded with `/context all`.
- [ ] Add one `.claude/rules/` file scoped to your API folder.
- [ ] Add `Read(./.env)` to `deny`, ask Claude to read `.env`, and watch it get blocked.
- [ ] Open `/memory`, see what auto memory saved after a few sessions, and edit one note.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/init` | Generate a starter `CLAUDE.md` | 2.1 |
| `/memory` | Open `CLAUDE.md` files and auto memory; toggle auto memory | 2.1, 2.3 |
| `/context all` | See which memory files loaded | 2.1 |
| `@path` in `CLAUDE.md` | Import a file | 2.2 |
| `.claude/rules/*.md` + `paths:` | Rules that load only for matching files | 2.2 |
| `CLAUDE.local.md` | Private project notes (gitignore it) | 2.2 |
| `~/.claude/projects/<project>/memory/` | Auto memory files | 2.3 |
| `.claude/settings.json` / `.local.json` | Team / personal project settings | 2.4, 2.5 |
| `/config`, `/status` | Change settings; see setting sources | 2.5 |
| `Shift+Tab`, `--permission-mode` | Change permission mode | 2.6 |
| `permissions.allow` / `ask` / `deny` | Permission rules (deny → ask → allow) | 2.7 |
| `/permissions` | View and manage rules | 2.7 |
| `/sandbox` | Turn on OS-level limits for shell commands | 2.8 |

---

[⬅ Phase 1](../01-install-interfaces-sessions/README.md) · [⬆ Playbook home](../README.md) · [Start: CLAUDE.md: project memory ➡](01-claude-md/README.md)
