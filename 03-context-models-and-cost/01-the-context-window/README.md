# 3.1 The context window

> **Phase 3 · Context, models, effort and cost** · Step 1 of 5
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The **context window** holds everything Claude knows in this session: instructions, `CLAUDE.md`, memory, tool names, your messages, every file it read, every command output and its own replies.
- **Every turn re-sends the whole context** to the model. Old, unrelated history *"costs tokens on every message"* and crowds out what Claude needs next.
- Current models have a **1M-token window**, but by default Claude Code **compacts near 400K tokens** (about 367K in practice). Compaction replaces the history with a summary and reloads key files from disk.
- Your controls: `/clear` between unrelated tasks; `/compact <focus>` at natural breaks; subagents for big reads; `/context` to see what's using space.
- Running out of space is rarely the problem now. **Focus and cost** are.

## What it is

**In plain English:** the context window is Claude's working desk. Everything on the desk is visible to Claude at every turn. Things you put there stay there (and cost you something every turn) until you clear the desk or Claude Code tidies it by summarising.

From the official docs:

> "Claude Code's context window holds everything Claude knows about your session: your instructions, the files it reads, its own responses, and content that never appears in your terminal."

You met it briefly in [0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md). This step looks at what fills it, what each action costs, and how compaction works.

| Term | Meaning |
| --- | --- |
| **Token** | The unit models read and bill by, roughly a short word or part of one |
| **Context window** | The maximum number of tokens one request can hold; 1M on current models |
| **Compaction** | Replacing the conversation history with a summary to free space |
| **Auto-compact window** | The point at which compaction starts automatically |

## Why it matters

The Prompt caching docs explain the key fact: each turn is a new API request, the model keeps no memory between requests, so Claude Code **re-sends the full context every time**. A session that still contains three finished tasks pays for them on every turn of the fourth.

Two costs follow:

1. **Money and plan usage.** Every token on the desk is processed (or read from cache, [3.2](../02-prompt-caching/README.md)) on every turn.
2. **Focus.** The docs: *"Old conversation crowds out the files you need next."* Irrelevant history is noise Claude has to read past.

Older advice called this "context rot" and treated running out as the main danger. With 1M-token windows and automatic compaction, the Best practices page says running out *"is rarely the problem anymore"*, but `/clear` between tasks *"is still worth doing."*

## How it works

### What's on the desk before you type

The docs walk through an example session. The token counts are *"illustrative and vary with your CLAUDE.md size, MCP servers, and file lengths"*:

| Loaded at start | Example tokens |
| --- | --- |
| System prompt | 4,200 |
| Project `CLAUDE.md` | 1,800 |
| Auto memory (`MEMORY.md`) | 680 |
| Skill descriptions | 450 |
| `~/.claude/CLAUDE.md` | 320 |
| Environment info | 280 |
| MCP tool names | 120 |
| **Total before your first word** | **≈ 7,850** |

This is why a long `CLAUDE.md` matters ([2.1](../../02-memory-and-configuration/01-claude-md/README.md)): it's on the desk for every request.

### What each action adds

From the same example session:

| Action | Example tokens |
| --- | --- |
| Your prompt | 45 |
| Read `src/api/auth.ts` | 2,400 |
| Read `middleware.ts` | 1,800 |
| Search for `refreshToken` | 600 |
| Edit `auth.ts` | 400 |
| `npm test` output | 1,200 |
| Formatter hook output | 100–120 |
| A subagent's **summary** of its research | 420 (the subagent itself used 9,890 tokens in **its own** window) |
| A skill's body when invoked | 620 |

Two lessons from this table:

- **File reads and command output are the big items.** A few files and a test run quickly outweigh your prompts.
- **Subagents keep big reads off your desk.** Research that costs 9,890 tokens returns as a 420-token summary. *"Send research to a subagent so the file contents stay in its context window, not yours."* (Phase 7.)

### Compaction: tidying the desk

**When:** Claude Code *"compacts automatically as you approach the auto-compact window."* On current 1M models the default window is **near 400K tokens** (about 367K in practice). You can change it:

| Command | Effect |
| --- | --- |
| `/autocompact` | Show the current window |
| `/autocompact 500k` | Compact later, saved for the current model |
| `/autocompact 1M` | Use the full window (compaction near ~967K) |
| `/autocompact auto` | Back to the default |

**What survives compaction** (from the docs):

| Item | After compaction |
| --- | --- |
| System prompt, output style | Still apply |
| Project-root `CLAUDE.md`, unscoped rules, auto memory | **Reloaded from disk** |
| Path-scoped rules, nested `CLAUDE.md` | Summarised away; reload when Claude touches matching files again |
| Plan from plan mode | Reloaded from disk |
| Files read or edited | Up to the **five most recently modified**, as text or as a path |
| Invoked skill bodies | Re-added, within size limits (oldest dropped first) |
| Background commands and subagents | Keep running |
| **Your conversation** | **Replaced by a summary** |

The docs' advice: *"If a rule must persist across compaction, drop the `paths:` frontmatter or move it to the project-root CLAUDE.md."*

**Steering the summary.** A bare compaction guesses what's important. Better:

- **`/compact` with a focus:** `/compact focus on the auth bug fix`. *"The summary keeps what you choose instead of what the automatic pass guesses is important."*
- **A standing instruction in `CLAUDE.md`** (from the Costs docs):

  ```markdown
  # Compact instructions

  When you are using compact, please focus on test output and code changes.
  ```

- **Partial compaction:** `/rewind` → **Summarize from here** or **Summarize up to here** ([1.6](../../01-install-interfaces-sessions/06-checkpointing-and-rewind/README.md)).

### Seeing what's on the desk

`/context` gives *"a live breakdown by category with optimization suggestions, including which CLAUDE.md and auto memory files loaded."* In fullscreen mode, `/context all` shows the per-file list.

### The four habits

From the context window page and Best practices:

1. **`/clear` when switching to unrelated work.** It costs nothing, and the old session stays resumable ([1.5](../../01-install-interfaces-sessions/05-managing-sessions/README.md)).
2. **`/compact <focus>` at natural breaks** within one long task, ideally before starting a big new part.
3. **Delegate big reads to subagents** so only the summary lands on your desk.
4. **Keep the always-loaded layer small:** a short `CLAUDE.md`, path-scoped rules, MCP servers you actually use.

## Hands-on example

Use your practice project.

**1. Measure the empty desk.** Start a fresh session and run:

```text
/context
```

Note the total and the biggest categories. Which `CLAUDE.md` and memory files loaded?

**2. Fill it with real work.**

```text
Explain how authentication works in this project, from the login route to the database.
Read whatever files you need.
```

Run `/context` again. **What you should see:** a large jump, mostly from file reads, not from your prompt.

**3. Compare with a subagent.** Run `/clear`, then:

```text
Use a subagent to investigate how authentication works, from the login route to the database,
and give me a 10-line summary.
```

Run `/context`. **What you should see:** a much smaller increase. The file reads happened in the subagent's own window, and only the summary came back.

**4. Compact with a focus.** Continue the session with a couple of follow-up questions, then:

```text
/compact keep only the summary of the auth flow and the file paths involved
```

Run `/context` once more, then ask a question about the auth flow to confirm the important part survived.

**5. Add compact instructions.** Add a `# Compact instructions` section to your `CLAUDE.md` with one line about what matters most in your project (for example test output and code changes).

## Use cases

| Situation | What to do |
| --- | --- |
| Finished a feature, starting a bug fix | `/clear` |
| A long debugging session finally found the cause | `/compact keep the root cause and the fix plan` |
| "Find every place we use the old API" across a big repo | Delegate the search to a subagent |
| A session feels slow and expensive | `/context` to find the biggest item, then `/usage` ([3.4](../04-managing-costs/README.md)) |
| A path-scoped rule must survive compaction | Remove `paths:` or move it to the root `CLAUDE.md` |
| Working on one huge task for hours | Raise the window with `/autocompact`, or compact at each milestone with a focus |

## Common mistakes

- **One session for the whole day** → every turn pays for every earlier task. **Fix:** `/clear` between unrelated tasks.
- **Bare `/compact`** → the summary may drop what you needed. **Fix:** always give a focus.
- **Pasting huge logs into the prompt** → thousands of tokens on every later turn. **Fix:** save to a file and let Claude search it, or have a subagent analyse it.
- **Assuming rules always stay loaded** → path-scoped rules are summarised away on compaction. **Fix:** keep critical rules in the root `CLAUDE.md`.
- **Treating the 1M window as a reason to never clear** → you pay for the history on every turn. **Fix:** big windows are for big tasks, not for keeping old tasks around.

## Senior-engineer tips

- **Think in "cost per turn".** A token added early is paid for again on every later turn. Expensive context is best added late, or kept in a subagent.
- **Design the always-loaded layer.** System prompt, `CLAUDE.md`, memory, skill descriptions and MCP tool names are on every request. Every line there should earn its place.
- **Compact at milestones, not when forced.** You choose a good focus at a milestone; the automatic pass has to guess.
- **Use `/context` as a profiler.** When a session misbehaves or costs too much, check what's actually on the desk before changing prompts.
- **Prefer fresh sessions from written state.** A spec or notes file plus a fresh session beats a long session with a fuzzy summary. Phase 4's loop is built on this.

## Try it yourself

- [ ] Run `/context` at the start and end of a session and note what grew (the syllabus exercise for this phase). *(done when: you can name the two biggest additions)*
- [ ] Do one investigation directly and once through a subagent, and compare the `/context` increase. *(done when: you've written down both numbers)*
- [ ] Add a `# Compact instructions` section to your `CLAUDE.md`. *(done when: a compaction keeps what it names)*
- [ ] Use `/compact <focus>` at one natural break in a long task. *(done when: Claude still answers correctly about the focused part afterwards)*

## Check your understanding

1. Why does old, unrelated history cost you something on every turn?
2. Roughly how big are current context windows, and when does auto-compaction start by default?
3. Name three things that are reloaded from disk after compaction, and one that's only summarised.
4. How does a subagent reduce what lands in your context?
5. What are two ways to control what a compaction keeps?

<details>
<summary>Answers</summary>

1. Each turn is a new request, and Claude Code re-sends the whole context, so old history is processed (or read from cache) every time.
2. 1M tokens on current models; by default compaction starts near 400K tokens (about 367K in practice).
3. Reloaded: project-root `CLAUDE.md`, unscoped rules, auto memory, the plan. Summarised: the conversation itself (and path-scoped rules and nested `CLAUDE.md` files, which reload on demand later).
4. It does its reading in its own context window and returns only a summary, so the file contents never land in yours.
5. Any two: `/compact <focus>`; a "Compact instructions" section in `CLAUDE.md`; `/rewind` → Summarize from here / up to here.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/context` | Context usage by category, with suggestions |
| `/context all` | Per-file list (fullscreen mode) |
| `/clear` | Empty context; old session saved |
| `/compact <focus>` | Summarise, keeping what you name |
| `# Compact instructions` in `CLAUDE.md` | Standing guidance for every compaction |
| `/autocompact [500k\|1M\|auto]` | Show or change when auto-compaction starts |
| `/rewind` → Summarize | Partial compaction |
| Near 400K (~367K) | Default auto-compaction point on 1M models |

## Sources

**Official docs:**

- [Explore the context window](https://code.claude.com/docs/en/context-window.md): what loads, what each action costs, what survives compaction, `/compact`, `/context`
- [Model configuration](https://code.claude.com/docs/en/model-config.md): 1M windows, auto-compaction window, `/autocompact`
- [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): every turn re-sends the full context
- [Manage costs effectively](https://code.claude.com/docs/en/costs.md): "Compact instructions" in `CLAUDE.md`
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "What you can stop doing", keep cost and context down

**Video companion (Udemy):** lectures 82 (Context Management), 83 (Context Rot) and 119–129 (AI fundamentals). Lecture 83 treats context rot as the main limit; the current docs say focus and cost matter more.

---

[⬅ Phase 3 overview](../README.md) · [⬆ Phase 3](../README.md) · [Prompt caching ➡](../02-prompt-caching/README.md)
