# 6.1 Choosing the right extension

> **Phase 6 · Extending Claude Code: skills, hooks, MCP, plugins** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~12 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code's built-in tools cover most coding. **Extensions** add what Claude *knows* (`CLAUDE.md`, rules, skills), what it can *reach* (MCP, code intelligence), *where* work happens (subagents) and what happens *automatically* (hooks). **Plugins** package them to share.
- Each one loads differently, so each one **costs context differently**. `CLAUDE.md` costs tokens on every request. Skills cost only a description until used. MCP tools cost a name until used. Hooks cost nothing unless they return output.
- Instructions (`CLAUDE.md`, skills, output styles) are **requests**. Only a hook (or a permission rule) is **enforcement**. If a rule must hold every time, it's a hook.
- Don't install everything on day one. Add each feature **when its trigger appears**: Claude gets something wrong twice → `CLAUDE.md`; same prompt again and again → skill; a second repo needs the same setup → plugin.

## What it is

In plain words: an extension is anything you add to Claude Code to fit it to your project. There are seven main kinds. You've met three already: `CLAUDE.md` and rules ([2.1](../../02-memory-and-configuration/01-claude-md/README.md), [2.2](../../02-memory-and-configuration/02-imports-rules-and-local-files/README.md)) and output styles ([3.5](../../03-context-models-and-cost/05-output-styles/README.md)). This phase adds the rest.

The docs define the extension layer as *"features you add to customize what Claude knows, connect it to external services, and automate workflows"*. Each one plugs into a different part of the [agentic loop](../../00-how-claude-code-works/02-the-agentic-loop/README.md):

| Feature | What it does | When to use it | Example |
| --- | --- | --- | --- |
| **`CLAUDE.md`** | Persistent context loaded every conversation | Project conventions, "always do X" rules | "Use pnpm, not npm. Run tests before committing." |
| **`.claude/rules/`** | Instructions loaded every session, or only for matching paths | Folder- or language-specific guidelines | API conventions that load only for `src/api/**` |
| **Skill** | Instructions, knowledge and workflows Claude can use | Reusable content, reference docs, repeatable tasks | `/deploy` runs your deployment checklist |
| **Subagent** | Isolated context that returns a summary | Context isolation, parallel tasks | Research that reads many files but returns only findings |
| **MCP** | Connects to external services | External data or actions | Query your database, read your issue tracker |
| **Code intelligence** | Language-server navigation and diagnostics | Typed languages, large codebases | Jump to a definition instead of reading whole files |
| **Hook** | A script, HTTP request, MCP tool call, prompt or subagent run on an event | Automation that must run on every matching event | Run the formatter after every file edit |

**Plugins** are the packaging layer: *"A plugin bundles skills, hooks, subagents, and MCP servers into a single installable unit."* **Marketplaces** distribute plugins.

The docs also list newer features (dynamic workflows, cross-session messaging, artifacts). Phase 7 covers the parallel ones. This phase stays with the core seven.

## Why it matters

A developer read about every extension in one weekend and installed all of them. Monday's session started with a 600-line `CLAUDE.md`, nine MCP servers, 40 skills from three plugins and a hook that printed a page of output after every edit.

Claude got *worse*. The docs warn about exactly this: too much *"can fill up your context window, but it can also add noise that makes Claude less effective; skills may not trigger correctly, or Claude may lose track of your conventions."* Worse still, the one rule that really mattered, "never edit the migrations folder", was a line in `CLAUDE.md`. Claude ignored it under pressure, because a line in `CLAUDE.md` is a request.

Choosing the right extension fixes both problems. You pay context only for what you use, and you put hard rules where they're enforced.

## How it works

### The three questions

Ask these in order whenever you want to change how Claude behaves.

```mermaid
flowchart TD
    A[Something should change] --> B{Must it happen every time,<br/>with no exceptions?}
    B -->|yes| H[Hook or permission rule]
    B -->|no| C{Is it knowledge or<br/>an instruction?}
    C -->|always needed| M[CLAUDE.md or a rule]
    C -->|needed sometimes,<br/>or a workflow| S[Skill]
    C -->|no: it's access<br/>to a system| D{Does the system<br/>have a CLI?}
    D -->|yes| CLI[Let Claude use the CLI]
    D -->|no| MCP[MCP server]
    A --> E{Does a side task flood<br/>the conversation?}
    E -->|yes| SA[Subagent]
```

### What each costs in context

This table is from the docs. "Context cost" is what you pay on every request.

| Feature | When it loads | What loads | Context cost |
| --- | --- | --- | --- |
| **`CLAUDE.md`** | Session start | Full content of each file | Every request |
| **Output styles** | Session start, and when you switch | The active style's instructions | Every request |
| **Skills** | Session start + when used | Descriptions at start, full content when used | Low (descriptions every request) |
| **MCP servers** | Session start | Tool names; full schemas on demand | Low until a tool is used |
| **Code intelligence** | After file edits and on demand | Diagnostics after edits; symbol locations on lookup | Low; reduces file reads elsewhere |
| **Subagents** | When spawned | Fresh context with the specified skills | Isolated from the main session |
| **Hooks** | On trigger | Nothing (runs outside the conversation) | Zero, unless the hook returns output |

Two details change the picture:

- A skill with `disable-model-invocation: true` loads **nothing** until you call it, not even its description. Use it for side-effect workflows ([6.2](../02-skills/README.md)).
- Tool search is on by default, so idle MCP tools cost *"minimal context"*. But each server's tool names and instructions still load every session, so disconnect servers you don't use ([6.4](../04-mcp/README.md)).

To see the real numbers in your session, run `/context` ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)). `/context all` shows how many tokens each loaded MCP tool uses.

### Similar features, told apart

**`CLAUDE.md` vs rules vs skills.** All three hold instructions. They differ in when they load.

| | `CLAUDE.md` | `.claude/rules/` | Skill |
| --- | --- | --- | --- |
| **Loads** | Every session | Every session, or when matching files are opened | On demand, when invoked or relevant |
| **Scope** | Whole project | Can be scoped to file paths | Task-specific |
| **Best for** | Core conventions, build commands | Language- or folder-specific guidelines | Reference material, repeatable workflows |

The docs' rule of thumb: *"Keep CLAUDE.md under 200 lines. If it's growing, move reference content to skills or split into `.claude/rules/` files."*

**Skill vs subagent.** A skill is *content* that loads into a context. A subagent is a *worker* with its own context.

| | Skill | Subagent |
| --- | --- | --- |
| **Context impact** | Adds to your main window | Uses a separate window; only a summary returns |
| **Best for** | Reference material, invocable workflows | Tasks that read many files, parallel work |

They combine. A skill can run in a subagent with `context: fork` (6.2). A subagent can preload skills (Phase 7).

**Hook vs skill.** This is the most important pair.

| | Hook | Skill |
| --- | --- | --- |
| **Runs** | A shell command, HTTP request, MCP tool call, prompt or subagent | Instructions Claude reads and follows |
| **Triggered by** | Lifecycle events such as `PostToolUse` | You typing `/<name>`, or Claude matching the description |
| **Determinism** | Fires on its event without Claude deciding | Claude interprets; the outcome can vary |
| **Context cost** | Zero unless it returns output | Description each session; full content when used |

The docs say it plainly: *"An instruction like 'never edit `.env`' in CLAUDE.md or a skill is a request, not a guarantee. A `PreToolUse` hook that blocks the edit is enforcement."*

**MCP vs skill.** MCP gives Claude *access* to a system: tools plus connection and authentication. A skill gives Claude *knowledge* of how to use it well. A database MCP server plus a skill with your schema and query patterns is a common pair.

**MCP vs a CLI.** From Best practices: *"If that system has a CLI, that's usually the easiest way in. With `gh` installed and signed in, for example, Claude will open pull requests and read review comments without any explanation from you... For systems without a CLI, there's MCP."* (6.4 goes deeper.)

### Combining features

Real setups combine features. These pairs come from the docs:

| Pattern | How it works | Example |
| --- | --- | --- |
| **Skill + MCP** | MCP gives the connection; the skill teaches good use | MCP to your database; a skill documents the schema |
| **Skill + subagent** | A skill starts subagents for parallel work | An `/audit` skill runs security, performance and style subagents |
| **`CLAUDE.md` + skills** | Always-on rules point to on-demand detail | `CLAUDE.md`: "follow our API conventions"; a skill holds the full guide |
| **Hook + skill** | The hook enforces; the skill explains | A `PostToolUse` hook runs the linter; a `/fix-lint` skill says how your team fixes errors |
| **Hook + MCP** | A hook triggers an external action | Notify a channel when Claude edits critical files |

### When two places define the same thing

You can have a feature at personal, project and organization level. The docs' rules:

- **`CLAUDE.md` files and hooks:** *all* of them apply. Conflicting `CLAUDE.md` lines leave Claude to pick one, so keep them consistent.
- **Skills, subagents and MCP servers with the same name:** only one applies. An organization's managed one wins. Otherwise:
  - Skills: **your personal skill over the project's**. Plugin skills are prefixed (`/my-plugin:review`), so they never clash.
  - Subagents: the project's over your personal one.
  - MCP servers: your local-scope one, then the project's, then your user-scope one.

## Hands-on example

Audit your own setup before you add anything. Use your practice project.

1. Start a session and check the baseline:

   ```text
   /context
   ```

   Note the size of **Memory files**, **Skills** and **MCP tools**.

2. Ask Claude to classify what you already have:

   ```text
   List every instruction in CLAUDE.md and .claude/rules/. For each one, say
   whether it's (a) needed in every session, (b) needed only for some tasks,
   or (c) a rule that must never be broken. Don't change anything.
   ```

3. You should get a list like this:

   ```text
   (a) every session: "pnpm test runs the suite", "pnpm typecheck before done"
   (b) some tasks:    the 40-line section on writing database migrations
   (c) must never:    "never edit .env", "never touch prisma/migrations/ by hand"
   ```

4. Decide where each group moves:

   | Group | Moves to | Step |
   | --- | --- | --- |
   | (a) | Stays in `CLAUDE.md` | — |
   | (b) | A skill, such as `/new-migration` | 6.2 |
   | (c) | A `PreToolUse` hook plus a deny rule | 6.3, [2.7](../../02-memory-and-configuration/07-permission-rules/README.md) |

Don't move anything yet. Steps 6.2 and 6.3 build these pieces.

## Use cases

The docs' "build your setup over time" table. Most teams add features in roughly this order.

| When this happens | Add |
| --- | --- |
| Claude gets a convention or command wrong twice | A line in `CLAUDE.md` |
| You keep asking for shorter answers, more explanation or the same format | An output style |
| You keep typing the same prompt to start a task | A user-invoked skill (`/name`) |
| You paste the same playbook or multi-step procedure for the third time | A skill |
| You keep copying data from a browser tab Claude can't see | An MCP server |
| Claude reads many files to find where a symbol is defined or used | A code intelligence plugin |
| A side task floods your conversation with output you won't need again | A subagent |
| You want something to happen every time without asking | A hook |
| A second repository needs the same setup | A plugin |

The same triggers tell you when to *update* what you have. The docs: *"A repeated mistake or a recurring review comment is a CLAUDE.md edit, not a one-off correction in chat."*

## Common mistakes

- **Putting a hard rule in `CLAUDE.md`.** → Claude follows it most of the time, then breaks it once when it matters. **Fix:** a `PreToolUse` hook or a deny rule.
- **Putting reference material in `CLAUDE.md`.** → A 40-line migration guide costs tokens on every request, even when you're fixing CSS. **Fix:** move it to a skill, which loads only when needed.
- **Adding MCP for a system that has a CLI.** → One more server to configure, authenticate and keep in context. **Fix:** if `gh`, `aws` or `psql` already works in your shell, let Claude use it.
- **Installing a plugin "to see what it does".** → Its skill descriptions and MCP servers now load in every session, and its code runs as you ([6.6](../06-plugins-and-marketplaces/README.md)). **Fix:** read the details pane first, and disable what you don't use.
- **Using a skill for something that needs no judgment.** → "Format the file after every edit" sometimes gets skipped. **Fix:** anything mechanical and every-time is a hook.

## Senior-engineer tips

- **Start with nothing.** The docs: *"Start with CLAUDE.md for project conventions, then add other extensions as specific triggers come up."* An extension you can't name a trigger for is noise.
- **Ask "request or guarantee?"** before writing any rule. Requests go in `CLAUDE.md` or skills. Guarantees go in hooks and permission rules.
- **Measure, don't guess.** Run `/context` before and after adding an extension. If a plugin adds 3,000 tokens to every request and you use it once a week, disable it between uses.
- **Pair hooks with skills.** A hook gives you consistency. A skill tells Claude how to respond when the hook fires. Neither alone is as good.
- **Prefer project scope for team rules, personal scope for taste.** A team's formatter hook belongs in `.claude/settings.json`. Your notification sound belongs in `~/.claude/settings.json`.

## Try it yourself

- [ ] Run the hands-on audit on your practice project and write the (a)/(b)/(c) list into your `NOTES.md`. *(done when: every current instruction has a group and a destination)*
- [ ] Look back at your last week of sessions. Find one trigger from the "build your setup over time" table that has already happened. *(done when: you've named the trigger, the feature it calls for, and the step in this phase that builds it)*
- [ ] Take your three "must never" rules from step 0.3. For each, write the enforcement you'll build in 6.3: `PreToolUse` hook, `PostToolUse` hook, `Stop` hook or deny rule. *(done when: three rules, three mechanisms)*

## Check your understanding

1. Your `CLAUDE.md` says "never run database migrations against production". Is that enough? What would you add?
2. Which costs more context in a session where you never use it: a 300-line skill, or a 300-line `.claude/rules/` file with no `paths:` filter?
3. You need Claude to read tickets from your issue tracker. The tracker has a well-documented CLI. MCP server or CLI?
4. Both `~/.claude/skills/deploy/` and the project's `.claude/skills/deploy/` exist. Which runs when you type `/deploy`?
5. When does a subagent help more than a skill?

<details>
<summary>Answers</summary>

1. No. A `CLAUDE.md` line is a request. Add enforcement: a `PreToolUse` hook that blocks the matching command, and a deny rule for it ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).
2. The rules file. Without `paths:` it loads every session in full. The skill costs only its description until it's used.
3. The CLI, if it's installed and signed in. Best practices calls a CLI *"usually the easiest way in"*. MCP is for systems without one.
4. The personal one. For skills, the personal one wins over the project's (an organization's managed skill would win over both).
5. When the work reads or produces a lot that you won't need again, such as a search across many files. The subagent's context is separate, and only a summary comes back. A skill's content goes into your main context.

</details>

## Quick reference

| Need | Use | Context cost |
| --- | --- | --- |
| Always-on facts and conventions | `CLAUDE.md` (under 200 lines) | Every request |
| Folder-specific guidance | `.claude/rules/*.md` with `paths:` | Only when matching files are used |
| Sometimes-needed knowledge, or a `/name` workflow | Skill | Description only, until used |
| Side-effect workflow only you trigger | Skill with `disable-model-invocation: true` | Zero until invoked |
| Must happen every time | Hook | Zero unless it returns output |
| Must never happen | `PreToolUse` hook + deny rule | Zero |
| A system with no CLI | MCP server | Tool names; schemas on demand |
| Symbol lookup and type errors | Code intelligence plugin | Low |
| Isolate a noisy side task | Subagent | Separate context |
| Share a setup across repos | Plugin | Sum of what it contains |
| See what's loaded | `/context`, `/context all` | — |

## Sources

**Official docs:**

- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): feature table, "build your setup over time", feature comparisons, precedence, combining features, context cost by feature
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Connect the tools Claude needs" (CLI vs MCP)

**Video companion (Udemy):** 89, 99

---

[⬅ Phase 6 overview](../README.md) · [⬆ Phase 6](../README.md) · [Skills ➡](../02-skills/README.md)
