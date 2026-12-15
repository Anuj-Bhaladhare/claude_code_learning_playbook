# 10.3 Reference pages

> **Phase 10 · Habits and reference** · Step 3 of 3
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~9 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- These are **look-up pages, not reading assignments**. Bookmark them; open the right one when a question comes up.
- **Exact syntax:** the [CLI reference](https://code.claude.com/docs/en/cli-reference.md) (every `claude` flag and subcommand), [Commands](https://code.claude.com/docs/en/commands.md) (every slash command and bundled skill), [All settings](https://code.claude.com/docs/en/settings-reference.md), [Environment variables](https://code.claude.com/docs/en/env-vars.md), the [Tools reference](https://code.claude.com/docs/en/tools-reference.md) and the [Hooks reference](https://code.claude.com/docs/en/hooks.md).
- **When something's wrong:** [Troubleshooting](https://code.claude.com/docs/en/troubleshooting.md) (performance, hangs, search), [Debug your configuration](https://code.claude.com/docs/en/debug-your-config.md) (something you configured didn't load or apply) and the [Error reference](https://code.claude.com/docs/en/errors.md) (look up an exact error message).
- **Everything else:** the [full docs index](https://code.claude.com/docs/llms.txt), with every page and a one-line description. Add `.md` to any docs URL for plain markdown.
- Or just **ask Claude Code about itself**: it looks up the current docs, so the answer isn't limited to the version you have installed.

## What it is

In plain words: you won't remember every flag, setting and hook field, and you shouldn't try. Senior engineers know *where to look* and look things up quickly. This step is a map of the reference pages and which question each one answers.

The playbook's rule throughout has been: the docs are the source of truth, because Claude Code changes almost every week. These pages are where that truth lives.

## Why it matters

A developer remembered that "there's a flag to cap turns" but not its name, tried three guesses, and gave up on capping the run. It ran for 40 minutes. The CLI reference would have answered in ten seconds: `--max-turns`, print mode only.

Another spent an hour wondering why a hook didn't fire. Debug your configuration has a section for exactly that ("Check hooks"), starting with `/hooks`.

Knowing which page answers which question turns an hour of guessing into a minute of reading.

## How it works

### Which page for which question

| Question | Page | What's there |
| --- | --- | --- |
| "What's the flag for...?" | [CLI reference](https://code.claude.com/docs/en/cli-reference.md) | Tables of `claude` subcommands (e.g. `claude auth status`, `claude doctor`) and flags, with version requirements |
| "Is there a slash command for...?" | [Commands](https://code.claude.com/docs/en/commands.md) | Every in-session command and bundled skill; also grouped by workflow stage |
| "Which settings key controls...?" | [All settings](https://code.claude.com/docs/en/settings-reference.md) | A settings index; each key's type, default and which files it can go in |
| "Is there an environment variable for...?" | [Environment variables](https://code.claude.com/docs/en/env-vars.md) | How to set them, precedence, and an alphabetical table of variables |
| "What exactly is this tool called, and does it ask permission?" | [Tools reference](https://code.claude.com/docs/en/tools-reference.md) | Every tool name (the exact strings for permission rules and hook matchers) and per-tool behavior |
| "What does this hook event receive, and what does exit 2 do?" | [Hooks reference](https://code.claude.com/docs/en/hooks.md) | Event list, configuration, input and output, exit codes |
| "It's slow, hangs or can't find files" | [Troubleshooting](https://code.claude.com/docs/en/troubleshooting.md) | Performance and stability, plus a symptom table pointing to other pages |
| "Claude ignores my `CLAUDE.md`, skill, hook or MCP server" | [Debug your configuration](https://code.claude.com/docs/en/debug-your-config.md) | What loaded, resolved settings, MCP, hooks, a clean-config test |
| "What does this error message mean?" | [Error reference](https://code.claude.com/docs/en/errors.md) | A "Find your error" table mapping exact messages (e.g. `API Error: Repeated 529 Overloaded errors`) to fixes |
| "Is there a page about...?" | [Full docs index](https://code.claude.com/docs/llms.txt) | Every page, grouped (Getting started, Build with Claude Code, Plugins, Configuration, Reference, Agent SDK...) |

### The debugging toolkit

From Debug your configuration, the commands to reach for when something you set up doesn't apply:

| Command | Shows |
| --- | --- |
| `/context` (`/context all`) | What's in the context window: `CLAUDE.md`, memory, skills, MCP tools |
| `/status` | Which settings sources are active, and whether managed settings apply |
| `/hooks` | Configured hooks, by event |
| `/mcp` | MCP servers and their status |
| `/permissions` | The resolved allow, ask and deny rules |
| `/skills`, `/memory` | Skills and memory files |
| `/doctor` | An in-session checkup that proposes fixes you confirm |
| `/debug [issue]` | Turns on debug logging for the session |
| `claude doctor` | Install and settings diagnostics from the shell, without starting a session |
| `claude --debug` (e.g. `--debug=hooks,mcp`) | Starts a session with debug logging |
| `claude --safe-mode` | Starts with customizations turned off, to test against a clean setup |

A good order: `/context` (did it load?) → `/status` (which settings won?) → the feature's own command (`/hooks`, `/mcp`, `/permissions`) → `claude --safe-mode` (is my configuration the cause?).

### Reading the docs efficiently

- **Plain markdown:** add `.md` to any docs URL, as this playbook's links do.
- **Version requirements** are written next to features ("requires Claude Code v2.1.xxx or later"). Compare with `claude --version`.
- **Ask Claude.** Questions like *"how do I set up hooks?"* make Claude Code look up the current documentation ([0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md)).
- **Interactive lessons:** `/powerup` inside Claude Code.

## Hands-on example

Five look-ups, each with a page and a time limit of two minutes. Bookmark the pages as you go.

1. **"What's the flag to cap spend in a `-p` run?"** → CLI reference. *(Answer: `--max-budget-usd`.)*
2. **"Which slash command shows what changed since my last update?"** → Commands, or the changelog. *(Answer: `/changelog`.)*
3. **"What's the exact tool name for web page fetching, for a deny rule?"** → Tools reference. *(Answer: `WebFetch`.)*
4. **"What does exit code 2 do in a `PostToolUse` hook?"** → Hooks reference. *(Answer: it can't block, since the tool already ran; stderr is shown to Claude.)*
5. **"A rule in my `CLAUDE.md` seems ignored. Where do I start?"** → Debug your configuration. *(Answer: `/context` to confirm the file loaded, then check for conflicting instructions with `/doctor prompt-audit`.)*

Then try the debugging toolkit on your practice project:

```text
/context
```

```text
/status
```

```bash
claude doctor
```

Note anything surprising, such as a settings source you forgot about.

## Use cases

| Situation | Page or command |
| --- | --- |
| Writing a CI or headless command | CLI reference |
| Writing a permission rule or hook matcher | Tools reference (exact names), Hooks reference |
| A setting from a tutorial doesn't work | All settings (does the key still exist? which file?) |
| An unfamiliar error message | Error reference |
| Claude Code is slow or uses a lot of memory | Troubleshooting |
| A skill, hook or MCP server didn't load | Debug your configuration, `/context`, `/hooks`, `/mcp` |
| "Does Claude Code have a feature for...?" | The full docs index, or ask Claude |

## Common mistakes

- **Guessing flag or setting names.** → Unknown keys are often ignored silently. **Fix:** look them up in the CLI reference or All settings.
- **Reading reference pages cover to cover.** → Hours spent, little remembered. **Fix:** use them as look-ups, starting from a question.
- **Trusting a blog post or video over the docs.** → Commands and defaults change. **Fix:** check the docs page and its version note.
- **Debugging by trial and error.** → Many changes, no idea which mattered. **Fix:** `/context` → `/status` → the feature's command → `--safe-mode`.

## Senior-engineer tips

- **Bookmark the ten pages in week 1** (the syllabus's advice) and keep them in one browser folder.
- **Start every investigation with what loaded.** Most "Claude ignored my config" problems are "the config didn't load", and `/context` shows that in seconds.
- **Use the index to discover.** Skim `llms.txt` once a month; new pages appear as features ship.
- **When the playbook and the docs disagree, the docs win.** This playbook was verified on 2026-12-15; the docs keep moving.

## Try it yourself

- [ ] Bookmark all ten reference pages. *(done when: they're in one folder and you can open each in one click)*
- [ ] Do the five look-ups in under two minutes each. *(done when: each has an answer and a page)*
- [ ] Debug one real problem with the toolkit order. *(done when: you found the cause using `/context`, `/status` or a feature command, not guessing)*

## Check your understanding

1. Where do you find the exact name of a tool for a permission rule?
2. A hook you configured never runs. Which page and which command first?
3. What's the difference between `/doctor` and `claude doctor`?
4. How do you test whether your own configuration is causing a problem?
5. How do you get a docs page as plain markdown?

<details>
<summary>Answers</summary>

1. The Tools reference: its tool names are the exact strings used in permission rules and hook matchers.
2. Debug your configuration ("Check hooks"), starting with `/hooks` to confirm it's listed under the right event.
3. `/doctor` is an in-session checkup that proposes fixes you confirm. `claude doctor` runs from the shell and prints install and settings diagnostics without starting a session.
4. Start with `claude --safe-mode`, which turns customizations off. If the problem disappears, your configuration is the cause.
5. Add `.md` to its URL.

</details>

## Quick reference

| Page | Use it for |
| --- | --- |
| [CLI reference](https://code.claude.com/docs/en/cli-reference.md) | `claude` flags and subcommands |
| [Commands](https://code.claude.com/docs/en/commands.md) | Slash commands and bundled skills |
| [All settings](https://code.claude.com/docs/en/settings-reference.md) | Settings keys |
| [Environment variables](https://code.claude.com/docs/en/env-vars.md) | Environment variables |
| [Tools reference](https://code.claude.com/docs/en/tools-reference.md) | Tool names and behavior |
| [Hooks reference](https://code.claude.com/docs/en/hooks.md) | Hook events, input, output, exit codes |
| [Troubleshooting](https://code.claude.com/docs/en/troubleshooting.md) | Performance, hangs, search |
| [Debug your configuration](https://code.claude.com/docs/en/debug-your-config.md) | Config that didn't load or apply |
| [Error reference](https://code.claude.com/docs/en/errors.md) | Error messages |
| [Full docs index](https://code.claude.com/docs/llms.txt) | Every page |

## Sources

**Official docs:**

- [CLI reference](https://code.claude.com/docs/en/cli-reference.md), [Commands](https://code.claude.com/docs/en/commands.md), [All settings](https://code.claude.com/docs/en/settings-reference.md), [Environment variables](https://code.claude.com/docs/en/env-vars.md), [Tools reference](https://code.claude.com/docs/en/tools-reference.md), [Hooks reference](https://code.claude.com/docs/en/hooks.md): what each page covers
- [Troubleshooting](https://code.claude.com/docs/en/troubleshooting.md), [Debug your configuration](https://code.claude.com/docs/en/debug-your-config.md), [Error reference](https://code.claude.com/docs/en/errors.md): debugging commands and how errors are organized
- [Full docs index](https://code.claude.com/docs/llms.txt)

**Primary syllabus:** "Reference pages to keep open".

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Daily habits](../02-daily-habits/README.md) · [⬆ Phase 10](../README.md) · [🏁 Back to playbook home](../../README.md)
