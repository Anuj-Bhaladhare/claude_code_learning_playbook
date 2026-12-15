# 1.4 Slash commands

> **Phase 1 · Install, interfaces and sessions** · Step 4 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **command** is an instruction you type as `/name` at the **start** of a message. Text after the name becomes its arguments, e.g. `/compact keep the API changes`.
- Commands come in kinds: **built-in** commands (behaviour coded into the CLI) and **bundled skills** (a prompt handed to Claude, such as `/code-review` or `/doctor`). Your own skills, plugins and MCP servers can add more.
- Type `/` to see what's available to you, or `/` plus letters to filter. The list depends on your platform, plan and setup.
- Learn about ten commands now: `/help`, `/clear`, `/compact`, `/context`, `/usage`, `/model`, `/status`, `/resume`, `/rewind` and `/doctor`. Look up the rest when you need them.
- Most commands typed while Claude is working wait until the turn ends; a few, such as `/status`, `/tasks` and `/usage`, run immediately.

## What it is

**In plain English:** commands are the control panel of a session. A normal prompt asks *Claude* to do something; a command usually tells *Claude Code* (the harness) to do something, such as clear the context, switch the model or show your usage.

From the official docs:

> "Type `/` to see the commands available to you, or type `/` followed by letters to filter."
> "A command is only recognized at the start of your message. Text that follows the command name becomes its arguments."

| Kind | What it is | Examples |
| --- | --- | --- |
| **Built-in command** | Behaviour coded into the CLI. It runs without the model deciding anything. | `/clear`, `/model`, `/context`, `/rewind` |
| **Bundled skill** | Ships with Claude Code, but is "a prompt handed to Claude": the model carries it out | `/doctor`, `/code-review`, `/verify`, `/batch`, `/loop` |
| **Bundled workflow** | A built-in dynamic workflow | `/deep-research` |
| **Your skills** | Skills you or your team write (Phase 6) | e.g. `/deploy-staging` |
| **Plugin and MCP commands** | Added by installed plugins, or prompts exposed by MCP servers (Phase 6) | Varies |

This connects to [0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md): a built-in command is deterministic harness behaviour, while a bundled skill is instructions the model follows.

**Reading the docs' argument notation:** `<arg>` is required and `[arg]` is optional. For example, `/add-dir <path>` needs a path; `/compact [instructions]` works with or without one.

## Why it matters

Most people discover commands one at a time, by accident, weeks apart. Meanwhile they do the slow version: closing and restarting `claude` to get a fresh context instead of `/clear`, guessing why a session feels slow instead of running `/context` or `/usage`, or giving up on a bad edit instead of `/rewind`.

A small, well-chosen set of commands covers most of your day. Knowing that the full list exists, and how to search it, covers the rest. The [Commands reference](https://code.claude.com/docs/en/commands.md) lists many dozens, and new ones arrive often, so the skill is **knowing the core set by heart and knowing where to look**.

## How it works

### Finding and running commands

- Type `/` to open the menu, and keep typing to filter.
- You can complete a command mid-prompt (type `/` after a space plus some letters, then `Tab`), but a command only **runs** when it's at the start of your message.
- **While Claude is working,** commands you send are queued until the turn ends. The docs name `/status`, `/tasks` and `/usage` as running immediately. `/model`, `/effort` and `/fast` also apply right away.
- **Availability varies.** *"Not every command appears for every user. Availability depends on your platform, plan, and environment."* Some commands are hidden from the menu and only run when you type their full name.
- In the terminal, you can chain skills: `/skill-a /skill-b do XYZ` (up to six).

### The core set: learn these first

| Command | What it does | When you use it |
| --- | --- | --- |
| `/help` | Show help and available commands | You're lost |
| `/clear [name]` | Start a new conversation with empty context; the old one stays available in `/resume`. Aliases: `/reset`, `/new` | Between unrelated tasks; after two failed corrections |
| `/compact [instructions]` | Summarise the conversation to free context, optionally with a focus | A long task you want to continue in the same session |
| `/context [all]` | A coloured grid of what's using the context window, with suggestions | Checking why a session feels heavy |
| `/usage` | Session cost, plan usage limits and activity stats. Aliases: `/cost`, `/stats` | Daily, and when a session felt expensive |
| `/model [model]` | Switch model (saved as default; press `s` in the picker for this session only) | Matching the model to the task (Phase 3) |
| `/status` | Version, model, account and connectivity | Checking which account you're on ([1.1](../01-install-and-sign-in/README.md)) |
| `/resume [session]` | Resume a session by ID or name, or open the picker. Alias: `/continue` | Picking up yesterday's work ([1.5](../05-managing-sessions/README.md)) |
| `/rewind` | Rewind the conversation and/or code to an earlier point. Aliases: `/checkpoint`, `/undo` | Undoing a bad attempt ([1.6](../06-checkpointing-and-rewind/README.md)) |
| `/doctor` | **Skill.** A setup checkup that diagnoses installation, settings, extension and `CLAUDE.md` problems and proposes fixes. Alias: `/checkup` | Something seems broken ([1.7](../07-terminal-setup-and-troubleshooting/README.md)) |

### Commands across a typical workflow

You'll meet these in later phases. For now, just know they exist and where they fit.

| Moment | Commands | Covered in |
| --- | --- | --- |
| **First session in a repo** | `/init` (starter `CLAUDE.md`), `/memory` (edit `CLAUDE.md` and auto memory), `/permissions` | Phase 2 |
| **During a task** | `/plan`, `/goal`, `/effort`, `/btw`, `/diff`, `/tasks`, `/add-dir` | Phases 1, 3, 4 |
| **Managing the session** | `/rename`, `/branch`, `/export`, `/copy`, `/recap` | [1.5](../05-managing-sessions/README.md) |
| **Before you ship** | `/verify`, `/code-review` (alias `/review`), `/security-review`, `/ship` | Phases 4, 5 |
| **Extending** | `/skills`, `/hooks`, `/mcp`, `/plugin`, `/agents` | Phases 6, 7 |
| **Automating** | `/loop`, `/schedule`, `/batch`, `/install-github-app` | Phases 7, 8 |
| **Settings and setup** | `/config`, `/theme`, `/terminal-setup`, `/sandbox`, `/login`, `/logout` | Phases 1, 2 |
| **Learning** | `/powerup` (interactive lessons), `/changelog` (release notes) | [0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md) |

### A few that deserve a closer look

**`/config` can set values directly.** `/config` opens the Settings interface, but you can also pass `key=value` pairs, e.g. `/config theme=dark` or `/config model=sonnet`. Run `/config --help` to list the keys it accepts.

**`/clear` vs `/compact`.**

| | `/clear` | `/compact [instructions]` |
| --- | --- | --- |
| Context after | Empty | A summary of the conversation |
| Old conversation | Saved; resume it with `/resume` | Replaced by the summary |
| Use when | Starting a new, unrelated task | Continuing the same task with less history |
| Tip | `/clear oauth-migration` names the session you're leaving, so it's easy to find later | Give a focus: `/compact keep the API changes and the test commands` |

**Commands you'll see in old tutorials but shouldn't use.** The docs list `/vim` as removed (use `/config` → Editor mode) and `/pr-comments` as removed (ask Claude directly). If a video uses a command that doesn't appear for you, check the [Commands reference](https://code.claude.com/docs/en/commands.md).

### Where your own commands come from

The docs: *"To add your own commands, see skills."* A skill you write in `.claude/skills/<name>/SKILL.md` becomes `/name`. MCP servers *"can expose prompts that appear as commands."* Phase 6 covers both. (Older material calls these "custom commands" or "slash commands"; the glossary now calls them **skills** and **commands**.)

## Hands-on example

Take a guided tour in any project. Your `~/loop-demo` copy is fine.

**1. Explore the menu.** Start `claude`, type `/` and scroll. Then type `/co` and see the list filter to commands like `/compact`, `/context`, `/config` and `/code-review`.

**2. Check your setup.**

```text
/status
```

Note your version, model and account. Press `Esc` to close.

**3. Do some work, then look at the cost.**

```text
explain @text_utils.py and suggest two improvements
```

```text
/context
```

```text
/usage
```

**What you should see:** `/context` shows a grid of what's using space, including system instructions, your `CLAUDE.md` if any, and the files Claude read. `/usage` shows the session cost or your plan usage.

**4. Compact with a focus, then check again.**

```text
/compact keep only the two suggested improvements
```

```text
/context
```

**What you should see:** less space used by the conversation, with the improvements still remembered. Ask *"what were the two improvements?"* to confirm.

**5. Clear and name what you leave behind.**

```text
/clear loop-demo-review
```

Then type `/resume` and find `loop-demo-review` in the picker. Press `Esc` to stay in the new session.

**6. Run a bundled skill.**

```text
/doctor
```

**What you should see:** Claude runs a setup checkup and reports problems, if any, with proposed fixes that it applies only after you confirm. Notice the difference: this one is carried out by the model, unlike `/status`.

## Use cases

| Situation | Command |
| --- | --- |
| Finished one task, starting an unrelated one | `/clear` (optionally `/clear <name>` for the old one) |
| A long debugging session is getting heavy but isn't done | `/compact <what to keep>` |
| "Why is this session so slow and expensive?" | `/context`, then `/usage` |
| A routine task on an expensive model | `/model` (press `s` for this session only) |
| Something about your install or config seems wrong | `/doctor` |
| You need yesterday's session | `/resume` |
| You want to save the conversation as text | `/export [filename]` |

## Common mistakes

- **Putting a command in the middle of a message** → it's sent as plain text to Claude, not run. **Fix:** start the message with the command.
- **Using a bare `/compact`** → the summary keeps whatever it guesses is important. **Fix:** give a focus: `/compact keep the API changes and the test commands`.
- **Using `/compact` when you need `/clear`** → you carry a summary of an unrelated task into the new one, and pay for it on every turn. **Fix:** a new unrelated task gets `/clear`.
- **Following an old tutorial's command list** → commands get renamed and removed. **Fix:** type `/` to see what exists for you, and check the Commands reference.
- **Assuming every command behaves the same** → a bundled skill like `/doctor` is carried out by the model and proposes changes; a built-in like `/status` just shows information. **Fix:** read what a command does before running it on an important project.

## Senior-engineer tips

- **Build a short personal list.** Keep the ten commands you use most in your `NOTES.md` until they're muscle memory.
- **Make `/clear` a reflex.** It costs nothing, and it stops the next task paying for the last one's history.
- **Check `/usage` daily** for the first few weeks. It shows you which habits are expensive faster than any guide can.
- **When you repeat the same prompt, that's a command waiting to exist.** The third time you type the same instructions, plan to turn them into a skill (Phase 6).
- **Read the changelog weekly** (`/changelog`). Commands change often, and new ones regularly replace a manual habit.

## Try it yourself

- [ ] Do the hands-on tour on your practice project. *(done when: you've run `/status`, `/context`, `/usage`, `/compact <focus>`, `/clear <name>` and `/doctor`)*
- [ ] Type `/` and write down five commands you didn't know about, with a one-line guess of what each does. Check your guesses in the Commands reference. *(done when: five commands checked)*
- [ ] Use `/clear` between every unrelated task for one full day. *(done when: you've noticed whether sessions felt faster)*
- [ ] Change one preference with the `key=value` form of `/config`. *(done when: the setting is applied without opening the Settings screen)*

## Check your understanding

1. Where in a message must a command appear to run?
2. What's the difference between a built-in command and a bundled skill? Give an example of each.
3. When should you use `/clear` and when `/compact`?
4. In the docs' notation, what does `/add-dir <path>` vs `/compact [instructions]` tell you?
5. A tutorial uses `/vim`, and it doesn't work for you. What happened, and what do you use instead?

<details>
<summary>Answers</summary>

1. At the very start. Text after the command name becomes its arguments.
2. A built-in command's behaviour is coded into the CLI (e.g. `/clear`, `/status`). A bundled skill is a prompt handed to Claude, which carries it out (e.g. `/doctor`, `/code-review`).
3. `/clear` when you start an unrelated task (empty context; the old session stays resumable). `/compact` when you continue the same task and want a shorter history, ideally with a focus.
4. `<path>` is required; `[instructions]` is optional.
5. `/vim` was removed. Turn on vim mode in `/config` → Editor mode.

</details>

## Quick reference

| Command | What it does |
| --- | --- |
| `/` | Open the command menu (type letters to filter) |
| `/help` | Help and available commands |
| `/clear [name]` | New conversation with empty context |
| `/compact [instructions]` | Summarise the conversation, optionally with a focus |
| `/context [all]` | Show context usage |
| `/usage` (`/cost`, `/stats`) | Cost, plan limits, activity |
| `/model [model]` | Switch model |
| `/status` | Version, model, account, connectivity |
| `/config [key=value]` | Settings (`/settings`) |
| `/resume [session]` | Resume a session (`/continue`) |
| `/rewind` | Rewind code and/or conversation (`/checkpoint`, `/undo`) |
| `/doctor` | Setup checkup (skill; `/checkup`) |
| `/export [filename]` | Export the conversation as text |
| `/powerup`, `/changelog` | Interactive lessons; release notes |

## Sources

**Official docs:**

- [Commands](https://code.claude.com/docs/en/commands.md): how commands work, all commands, kinds, availability, aliases
- [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): mid-prompt completion, which commands run immediately
- [Sessions](https://code.claude.com/docs/en/sessions.md): `/clear <name>`
- [Glossary](https://code.claude.com/docs/en/glossary.md): renamed terms (slash commands, custom commands)

**Video companion (Udemy):** lectures 74 (Commands: Cost and Context) and 76 (More Useful Claude Code Commands).

---

[⬅ Interactive mode and shortcuts](../03-interactive-mode/README.md) · [⬆ Phase 1](../README.md) · [Managing sessions ➡](../05-managing-sessions/README.md)
