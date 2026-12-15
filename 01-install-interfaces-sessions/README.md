# Phase 1 — Install, interfaces and sessions

> **Status:** ✅ Written · **Time:** Week 1 · **Video companion (Udemy):** 69–76 (skip 71 for now)

## Goal

Run Claude Code in the terminal and VS Code, steer a session from the keyboard, and undo anything safely. By the end of week 1 you can install and sign in correctly, move between interfaces, use the everyday keys and commands, keep tasks in separate named sessions, and recover from a bad attempt.

## Why this phase matters

Phase 0 gave you the mental model. This phase gives you **fluency**, the hands-on control that makes the model useful. People who skip it work slowly. They restart `claude` instead of using `/clear`, describe files instead of using `@`, keep one giant session for everything, and avoid bold requests because they don't trust undo.

Two things here also prevent real problems later: knowing **which account you're billed on** (an API key can quietly override your plan) and knowing **exactly what rewind can't undo** (Bash changes and remote actions).

## Before you start

- Finish [Phase 0](../00-how-claude-code-works/README.md), or at least read steps 0.1 and 0.2.
- Have a Claude subscription (Pro or higher) and your **practice project** in a git repository.
- Optional: VS Code (1.94.0 or later) or another supported editor, for step 1.2.

## Big picture

```mermaid
flowchart LR
    S1["1.1 Install<br/>and sign in"] --> S2["1.2 VS Code<br/>and desktop"] --> S3["1.3 Keys<br/>and prefixes"] --> S4["1.4 Commands"]
    S4 --> S5["1.5 Sessions<br/>name, resume, branch"] --> S6["1.6 Checkpoints<br/>and rewind"] --> S7["1.7 Terminal setup<br/>and troubleshooting"]
```

Steps 1.1–1.2 get you **running**. Steps 1.3–1.4 make you **fast** inside a session. Steps 1.5–1.6 let you **manage and undo** work across sessions. Step 1.7 removes **friction** and prepares you for when things break.

## Key ideas

- **Check your credential.** Your subscription login has the lowest priority; an approved `ANTHROPIC_API_KEY` wins. `/status` tells you what's active.
- **One engine, several windows.** The CLI, VS Code and Desktop share sessions and settings. Use graphical diffs for review and the CLI for full features.
- **Three prefixes do most of the work:** `/` for commands, `@` for files, `!` for running a shell command yourself (its output goes into the context).
- **One task, one session.** Name sessions with `/rename`, return with `claude --resume <name>`, and `/clear` freely, because the old session is saved.
- **Rewind is cheap but limited.** It restores files Claude edited with its file tools, not Bash changes or remote actions. Commit at every green state.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Install and sign in](01-install-and-sign-in/README.md) | ✅ Written |
| 2 | [VS Code and the desktop app](02-vs-code-and-desktop/README.md) | ✅ Written |
| 3 | [Interactive mode and shortcuts](03-interactive-mode/README.md) | ✅ Written |
| 4 | [Slash commands](04-slash-commands/README.md) | ✅ Written |
| 5 | [Managing sessions](05-managing-sessions/README.md) | ✅ Written |
| 6 | [Checkpointing and rewind](06-checkpointing-and-rewind/README.md) | ✅ Written |
| 7 | [Terminal setup and troubleshooting](07-terminal-setup-and-troubleshooting/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Install, sign in with Pro, and run `/doctor` until it's clean.
- [ ] Ask Claude for an overview of an existing project, then trace one feature from frontend to database.
- [ ] Make a risky change, then undo it with `/rewind`.
- [ ] Name a session, close the terminal, and resume it by name.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `curl -fsSL https://claude.ai/install.sh \| bash` | Native install (macOS, Linux, WSL) | 1.1 |
| `/status` | Account, sign-in method, version, model | 1.1 |
| `/login` / `/logout` | Switch account / sign out | 1.1 |
| `/ide`, `/desktop` | Connect to VS Code / move to the desktop app | 1.2 |
| `@path`, `! cmd`, `/` | File mention, shell mode, commands | 1.3 |
| `Esc`, `Ctrl+B`, `/tasks` | Interrupt; background a command; manage background work | 1.3 |
| `/btw <question>` | Side question, not saved to history | 1.3 |
| `Ctrl+J` or `\` + `Enter` | New line in any terminal | 1.3, 1.7 |
| `/clear [name]`, `/compact [focus]` | Fresh context; summarised context | 1.4 |
| `/context`, `/usage` | What's using context; cost and limits | 1.4 |
| `claude -n <name>`, `/rename <name>` | Name a session | 1.5 |
| `claude -c`, `claude --resume <name>` | Continue the latest session; resume by name | 1.5 |
| `/branch [name]` | Fork the session to try another approach | 1.5 |
| `Esc` `Esc`, `/rewind` | Rewind code and/or conversation | 1.6 |
| `/terminal-setup` | `Shift+Enter` keybinding for some terminals | 1.7 |
| `/doctor`, `claude doctor` | Setup checkup; installation diagnostics | 1.7 |

---

[⬅ Phase 0](../00-how-claude-code-works/README.md) · [⬆ Playbook home](../README.md) · [Start: Install and sign in ➡](01-install-and-sign-in/README.md)
