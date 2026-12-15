# 3.5 Output styles

> **Phase 3 · Context, models, effort and cost** · Step 5 of 5
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- An **output style** is *"a set of instructions that sets Claude's role, tone, and response format for every response in a session."*
- There are four built-in styles besides **Default**:
  - **Proactive:** fewer questions;
  - **Concise:** result first, no narration;
  - **Explanatory:** short `Insight` blocks;
  - **Learning:** leaves small pieces of code for you to write, marked `TODO(human)`.
- Switch with `/output-style <name>` (or `/config` → Output style). The new style applies from your next message and **keeps the prompt cache**.
- Custom styles are markdown files in `~/.claude/output-styles/` or `.claude/output-styles/`. Unless you set `keep-coding-instructions: true`, a custom style **drops Claude Code's software-engineering instructions**.
- Styles are model-followed instructions: they shape responses, but *"don't guarantee that something always happens."*

## What it is

**In plain English:** `CLAUDE.md` tells Claude about your *project*. An output style tells Claude how to *talk*: how long to be, how much to explain, what role to play. You switch it like changing a setting, instead of repeating "be brief" in every prompt.

From the official docs:

> "An output style changes the instructions Claude Code gives Claude." "Claude Code sends the active style's instructions with every request."

**Default** *"means no output style is selected. Claude Code adds no style instructions."* The built-in styles:

| Style | What it does (from the docs) | Good for |
| --- | --- | --- |
| **Default** | No style instructions | Everyday work |
| **Proactive** | "Claude starts work right away and makes reasonable assumptions rather than asking about routine decisions." It doesn't change your permission mode. | When you're tired of clarifying questions on routine choices |
| **Concise** | "Responses lead with the result and leave out preamble, narration, and recaps." Still writes fully for errors, failing tests, security warnings and destructive-action confirmations. | Fast iteration; fewer output tokens |
| **Explanatory** | "Claude adds short `Insight` blocks that explain the choices behind the code it writes." | "Getting to know a codebase" |
| **Learning** | "Claude explains its choices and leaves small pieces of code for you to write yourself", marked with `TODO(human)` | "Hands-on coding practice while the task still gets done" |

All built-in styles **keep** Claude Code's coding instructions; the four non-default ones add to them.

## Why it matters

Response format costs you twice: **attention** (reading long narration of what Claude did) and **output tokens** (which are billed). The docs: Explanatory and Learning *"produce longer responses than Default by design,"* and Concise *"does the opposite."*

It also matters for learning. If you're new to a codebase or a language, Explanatory teaches you while Claude works. If you want to keep your own skills sharp, Learning leaves deliberate gaps for you to fill. Choosing a style is choosing what kind of collaborator you want for this session.

## How it works

### Output style vs the other tools

From the docs' "Choose between an output style and other features":

| You want | Use |
| --- | --- |
| Every response in a certain voice, length or format, or Claude in a different role | **An output style** |
| Claude to know your project's conventions, commands and structure | **`CLAUDE.md`**: it *"stays loaded whichever style you pick"* |
| Instructions for one kind of task, such as a release checklist | **A skill** (Phase 6) |
| Something to happen every time without exception | **A hook** (Phase 6) |
| A helper with its own instructions, model and tools | **A subagent** (Phase 7) |
| An addition to Claude's instructions passed at startup | **`--append-system-prompt`**: it *"appends to the system prompt without removing anything"* |

They combine: `CLAUDE.md` for knowledge, an output style for responses, a hook for guarantees.

### Switching styles

| How | Details |
| --- | --- |
| `/output-style <style>` | E.g. `/output-style concise`. With no argument it lists styles and marks the current one. |
| `/config` → **Output style** | Pick from a menu |
| VS Code | Type `/` → **Output styles** |
| Settings | `"outputStyle": "Explanatory"`. The case must match the style name; the command ignores case. |

- **Where it's saved:** the command and menus save to `.claude/settings.local.json` (this project, just you). For a default across all projects, set `outputStyle` in `~/.claude/settings.json`; project settings take precedence over it.
- **When it applies:** *"When you switch styles mid-session, Claude uses the new style starting with your next message."*
- **Cache:** changing output style **keeps** the prompt cache ([3.2](../02-prompt-caching/README.md)).
- **Subagents:** forked subagents inherit the style; other subagents have their own system prompt, so *"styles don't change how they respond."*

### Custom styles

A custom style is a markdown file with optional YAML frontmatter and your instructions:

| Location | Scope |
| --- | --- |
| `~/.claude/output-styles/` | You, every project |
| `.claude/output-styles/` | This project (commit it to share) |

The docs' example:

```markdown
---
name: Diagrams first
description: Lead every explanation with a diagram
keep-coding-instructions: true
---

When explaining code, architecture, or data flow, start with a Mermaid diagram showing the structure, then explain in prose.

## Diagram conventions

Use `flowchart TD` for control flow and `sequenceDiagram` for request paths. Keep diagrams under 15 nodes.
```

**Frontmatter fields** (all optional):

| Field | Meaning |
| --- | --- |
| `name` | Shown in pickers; defaults to the file name |
| `description` | Shown in the `/config` picker |
| `keep-coding-instructions` | `true` keeps Claude Code's software-engineering instructions. **Default `false`.** |
| `force-for-plugin` | Plugin styles only: apply whenever the plugin is enabled |

> **The important default:** custom styles drop Claude Code's software-engineering section *"such as how to scope changes, write comments, and verify work, unless `keep-coding-instructions` is set to `true`."* If your style only changes *how Claude communicates*, set it to `true`. Leave it out only for non-coding roles (a writing assistant, a data analyst).

**Details:**
- A misspelled field is ignored without an error, and invalid YAML loads the style with no fields set (`claude --debug` shows the error).
- In the terminal, styles are read at startup, so **restart Claude Code** after creating or editing one.

### Cost

*"A style's instructions add input tokens, though prompt caching reduces this cost after the first request in a session."* The bigger effect is usually **output** length: Concise reduces it, Explanatory and Learning increase it.

## Hands-on example

Use your practice project.

**1. Try Concise.**

```text
/output-style concise
```

```text
Add a check that the email field isn't empty in the signup handler, and run the related tests.
```

Notice that the response leads with the result. Undo the change with `git checkout .`.

**2. Try Explanatory on unfamiliar code.**

```text
/output-style explanatory
```

```text
Explain how the session middleware works and fix any obvious issue you find.
```

Look for the `Insight` blocks.

**3. Try Learning.**

```text
/output-style learning
```

```text
Add a helper that formats a user's display name as "First L." and use it in the profile page.
```

**What you should see:** Claude does most of the work but leaves a `TODO(human)` for you to write. Write it, then ask Claude to check your code.

**4. Create a custom style.** Copy [examples/review-ready.md](examples/review-ready.md), which adds a "For the reviewer" summary to every change:

```bash
mkdir -p ~/.claude/output-styles
cp <path-to-playbook>/03-context-models-and-cost/05-output-styles/examples/review-ready.md ~/.claude/output-styles/
```

Restart Claude Code, run `/output-style review-ready`, and make a small change. Check that the summary includes the commands Claude ran and their results.

**5. Go back to Default.**

```text
/output-style default
```

## Use cases

| Situation | Style |
| --- | --- |
| Rapid iteration on code you know well | Concise |
| First weeks in a new codebase | Explanatory |
| Learning a new language or framework while shipping | Learning |
| Routine tasks where you don't want clarifying questions | Proactive |
| Your team wants every change summarised the same way | A custom style in `.claude/output-styles/` |
| Claude as a technical writer for docs | A custom style without `keep-coding-instructions` |

## Common mistakes

- **Putting project facts in an output style** → they belong in `CLAUDE.md`, which loads whatever style is active. **Fix:** styles for *how to respond*, `CLAUDE.md` for *what's true about the project*.
- **Forgetting `keep-coding-instructions: true` on a coding style** → Claude loses guidance on scoping changes and verifying work. **Fix:** set it to `true` unless the style is for a non-coding role.
- **Editing a custom style and expecting it to apply** → styles are read at startup in the terminal. **Fix:** restart Claude Code.
- **Using a style to enforce rules** → *"It doesn't guarantee that something always happens or never happens."* **Fix:** hooks and permission rules for guarantees.
- **Leaving Explanatory on for routine work** → longer responses cost output tokens and attention. **Fix:** switch back to Default or Concise when you no longer need the explanations.

## Senior-engineer tips

- **Match the style to your goal for the session, not your mood.** Learning while ramping up, Concise while executing, Default when unsure.
- **Use Learning deliberately to stay sharp.** Delegating everything can erode your own skills in a new stack. Learning keeps you writing the interesting parts.
- **Standardise review output with a team style.** A shared style that always lists files, reasons, evidence and risks makes every Claude change easier to review.
- **Keep custom styles short.** They're sent with every request. A few clear lines beat a page of preferences.
- **Combine, don't duplicate.** If a style and `CLAUDE.md` say the same thing, delete one. Duplicated instructions drift apart.

## Try it yourself

- [ ] Use Concise, Explanatory and Learning for one task each, and write one sentence on when you'd use each. *(done when: three sentences in `NOTES.md`)*
- [ ] Complete one `TODO(human)` from the Learning style. *(done when: Claude reviewed your code)*
- [ ] Install the `review-ready` example (or write your own style with `keep-coding-instructions: true`). *(done when: it appears in `/output-style` and works)*
- [ ] Set your preferred default style in `~/.claude/settings.json`, or decide to stay on Default. *(done when: decision made)*

## Check your understanding

1. What does an output style change, and what does it not change?
2. Name the four built-in styles besides Default and what each does.
3. What happens to Claude Code's software-engineering instructions in a custom style by default?
4. Where does `/output-style` save your choice, and when does it apply?
5. Does switching output style break the prompt cache?

<details>
<summary>Answers</summary>

1. It changes the instructions Claude Code gives Claude about role, tone and response format for the session. It doesn't change project knowledge (that's `CLAUDE.md`), permissions or enforcement.
2. Proactive (starts right away, assumes on routine decisions), Concise (result first, no narration), Explanatory (adds `Insight` blocks), Learning (explains and leaves `TODO(human)` pieces for you).
3. They're dropped unless `keep-coding-instructions: true` is set.
4. In `.claude/settings.local.json`; it applies from your next message.
5. No. Changing output style keeps the cache.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/output-style` | List styles; mark the current one |
| `/output-style <name>` | Switch (from the next message) |
| `/config` → Output style | Switch from a menu |
| `"outputStyle": "<Name>"` | Set in settings (case-sensitive) |
| `~/.claude/output-styles/`, `.claude/output-styles/` | Custom style locations |
| `keep-coding-instructions: true` | Keep Claude Code's coding instructions in a custom style |
| Default, Proactive, Concise, Explanatory, Learning | Built-in styles |

## Sources

**Official docs:**

- [Output styles](https://code.claude.com/docs/en/output-styles.md): built-in styles, changing style, custom styles, frontmatter, choosing between a style and other features, how styles work
- [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): changing output style keeps the cache
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): `CLAUDE.md` vs output style

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Managing costs and usage](../04-managing-costs/README.md) · [⬆ Phase 3](../README.md) · [Phase 4: The everyday engineering workflow ➡](../../04-everyday-engineering-workflow/README.md)
