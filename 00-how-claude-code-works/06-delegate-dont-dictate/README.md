# 0.6 Delegate, don't dictate

> **Phase 0 · How Claude Code works** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Work with Claude the way you'd **delegate to a capable colleague**: give the goal, the context and what "done" means, then let it work out which files to read and which commands to run.
- **Delegating isn't being vague.** A good delegation is specific about the *outcome* (the symptom, where to look, what "fixed" looks like) and leaves the *steps* to Claude.
- A useful shape for most prompts: **goal + context + constraints + done**.
- When you don't know exactly what you want yet, have Claude **interview you** and write a spec, then build from that spec in a fresh session.
- You have two built-in tutors: **`/powerup`** for interactive lessons, and **asking Claude Code about itself**.

## What it is

**In plain English:** *dictating* means telling Claude every step: "open this file, go to line 40, change this to that". *Delegating* means telling Claude what you need and why, and trusting it to work out how. Claude Code is built for delegation.

**From the official docs** ("How Claude Code works"):

> "Think of delegating to a capable colleague. Give context and direction, then trust Claude to figure out the details."

The docs' example of a delegating prompt:

```text
The checkout flow is broken for users with expired cards.
The relevant code is in src/payments/. Can you investigate and fix it?
```

> "You don't need to specify which files to read or what commands to run. Claude figures that out."

| | Dictating | Delegating |
| --- | --- | --- |
| **You give** | Steps | Goal, context, constraints, definition of done |
| **Claude does** | Types what you said | Investigates, decides, acts, verifies |
| **When you're wrong about a step** | Claude follows your mistake | Claude can find a better path |
| **Your attention goes to** | Every keystroke | The outcome and the review |
| **Scales to** | Small edits | Features, bugs, refactors |

## Why it matters

Dictating feels safe, because you stay in control. But it throws away the things that make an agent useful.

**It's slower.** You do the investigating, then type it out step by step, then check that each step was followed.

**It's often worse.** Your plan was made before anyone looked closely at the code. Claude, gathering context itself, might find that the bug is in a helper two files away, or that a utility already does what you were about to write. Dictation blocks those discoveries.

**It doesn't scale.** You can dictate a three-line change. You can't dictate a feature across twelve files, and later phases (parallel agents, automation) depend on delegation entirely.

Delegation does **not** mean handing over judgment. You still own the goal, the definition of done and the review. That's the senior-engineer job this playbook is about.

## How it works

### The shape of a good delegation

Delegating well means being precise about the **what** and leaving out the **how**. Four parts cover most prompts:

| Part | Question it answers | Example |
| --- | --- | --- |
| **Goal** | What do you want? | "Users can reset their password by email." |
| **Context** | What can't Claude see or wouldn't find? | "Login fails only after the session times out." "We decided in a meeting to drop the legacy API." Point at files with `@path`. |
| **Constraints** | What must it not do? | "No new libraries." "Follow the pattern in `HotDogWidget.php`." "Don't change the public API." |
| **Done** | How will you both know it's finished? | "A failing test reproduces it first, then passes." "The tests in `tests/auth` pass." |

The docs' before-and-after examples ([Best practices](https://code.claude.com/docs/en/best-practices.md)) show the same parts:

| Too thin | Delegated well | What was added |
| --- | --- | --- |
| *"fix the login bug"* | *"users report login fails after the session times out. look at token refresh in src/auth/, write a failing test that reproduces it, then fix it"* | Symptom (context), where to look (context), failing test (done) |
| *"add a calendar widget"* | *"follow the pattern in HotDogWidget.php and build a calendar widget that lets you pick a month and page between years. no new libraries"* | Pattern to follow (constraint), behaviour (goal), no new libraries (constraint) |

> "If you name the file, describe the symptom, and say what 'fixed' looks like up front, you usually save yourself a round of corrections later."

Notice that "look at token refresh in `src/auth/`" is a pointer, not dictation. It says *where to start*, not *what to type*.

### Delegating vs dictating, side by side

| Dictating ❌ | Delegating ✅ |
| --- | --- |
| "Open `user.py`, find `create_user`, add `email = email.lower()` on line 12." | "Signups with uppercase emails create duplicate accounts. Make emails case-insensitive everywhere a user is looked up or created, and add a test for the duplicate case." |
| "Run `grep -r 'TODO' src/` and then make a list." | "List the TODOs in `src/` grouped by how risky they are to leave." |
| "Change the button color to `#2563eb` in `Button.tsx`, then in `Header.tsx`, then in `Footer.tsx`." | "Use our primary color from `theme.ts` for every primary button. Don't hard-code colors." |

In each case, the delegated version tells Claude **why**, which lets it handle cases you didn't think of.

### When vague is fine

Not every prompt needs all four parts. The docs: *"when you're exploring rather than fixing something specific, a vague prompt like `what would you improve in this file?` is completely fine. You'll correct a bit more as you go, and that's the trade-off."*

| Task | How specific |
| --- | --- |
| Exploring, brainstorming, learning a codebase | Loose is fine |
| A bug or a feature you'll ship | Goal + context + done |
| Anything with hard limits | Add constraints, and enforce the real never-rules ([0.4](../04-deterministic-vs-model-followed-rules/README.md)) |

### Ask for the full version

When you want more than the minimum, say so. The docs' example:

```text
build the settings page from the mockup. be ambitious: empty and error states,
the save flow wired up, keyboard navigation, not just the layout
```

### When you don't know what you want yet: let Claude interview you

Sometimes you can't delegate because the goal isn't clear, even to you. Then delegate the *thinking* first. From the docs:

```text
I want to add rate limiting to the public API but haven't thought it through yet.
Interview me until you could write the spec, then write it to SPEC.md.
```

Claude *"comes back with multiple-choice questions"* and *"keeps asking until the answers add up to a spec."* Then *"start a fresh session to build from it, so the build begins with a clean context and a written definition of done."* Phase 4 turns this into a standard step: [4.4 Specs and plan mode](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/README.md).

### It's a conversation: refine, don't restart

The docs: *"Claude Code is conversational, so start with what you want, then refine."*

```text
You:  Fix the login bug
      ...Claude investigates and makes a change...
You:  That's not quite right. The issue is in the session handling.
```

*"When the first attempt isn't right, you don't start over. You iterate."* Remember the limit from [0.5](../05-why-sessions-go-wrong/README.md): after two failed corrections, `/clear` and write one better prompt.

### Words that don't help any more

- *"think step by step"*, *"be thorough"*: the docs say these *"are ordinary prompt text rather than keywords."* Use the effort setting for more reasoning (Phase 3).
- *"keep going, don't be lazy"*: unnecessary. If a run stops short, say `continue`.
- IMPORTANT, ALL CAPS: if a rule keeps being missed, enforce it ([0.4](../04-deterministic-vs-model-followed-rules/README.md)).

### Your two built-in tutors

You don't have to learn Claude Code only from documents.

1. **`/powerup`**: *"Discover Claude Code features through quick interactive lessons with animated demos."* Run it inside a session.
2. **Ask Claude Code about itself.** The docs: *"Claude Code can teach you how to use it. Ask questions like 'how do I set up hooks?' or 'what's the best way to structure my CLAUDE.md?' and Claude will explain."* Two built-in commands help with setup: `/init` *"generates a starter CLAUDE.md"*, and `/doctor` runs a setup checkup.

### Glossary: terms you'll meet from here on

Definitions from the official [Glossary](https://code.claude.com/docs/en/glossary.md), some shortened.

| Term | Meaning |
| --- | --- |
| **Agentic coding** | "A workflow where the AI can read files, run commands, and make changes autonomously while you watch, redirect, or step away." |
| **Agentic loop** | "The cycle Claude works through for every task: gather context, take action, verify results, and repeat until done." |
| **Agentic harness** | The tools, context management and execution environment around the model. "Claude Code is the harness; Claude is the model inside it." |
| **Tool** | "An action Claude can take: read a file, edit code, run a shell command, search the web, spawn a subagent." |
| **Session** | "A conversation tied to your current directory, with its own independent context window." |
| **Turn** | "One complete response from Claude within a session." |
| **Context window** | "The working memory for a session", holding conversation history, file contents, command output, `CLAUDE.md`, memory, skills and system instructions. |
| **Compaction** | "Automatic summarization of your conversation when it approaches the auto-compact window." |
| **Transcript** | "The stored record of a session." |
| **Checkpoint** | A restore point at each prompt you send; Claude Code snapshots the files Claude edits so you can restore them. |
| **CLAUDE.md** | "A markdown file of persistent instructions you write for Claude, loaded at the start of every session." |
| **Auto memory** | "Notes Claude writes for itself based on your corrections and preferences." |
| **Command** | "A reusable instruction you invoke by typing `/name` in the prompt." |
| **Permission mode** | "The baseline approval behavior for the session." Cycle with `Shift+Tab`. |
| **Plan mode** | "A permission mode where Claude researches and proposes changes." |
| **Auto mode** | A permission mode where "a separate classifier model reviews actions instead of you." |
| **Permission rule** | "A settings entry that allows, asks about, or denies a tool invocation based on the tool name and argument pattern." |
| **Hook** | "A user-defined handler that executes automatically at a specific point in Claude Code's lifecycle." |
| **Skill** | "A `SKILL.md` file containing instructions, knowledge, or a workflow that Claude adds to its toolkit." |
| **Subagent** | "A specialized AI assistant that runs in its own context window with a custom system prompt, specific tool access, and your permission rules." |
| **MCP server** | "A program that gives Claude tools, prompts, or resources over MCP." |
| **Plugin** | "A bundle of skills, hooks, subagents, and MCP servers packaged as a single installable unit." |
| **Verification loop** | "How a session knows the work is actually done instead of accepting a result that looks plausible." |
| **Prompt injection** | "Hostile instructions embedded in a file, web page, or tool result that attempt to redirect Claude toward actions you didn't ask for." |

**Renamed terms** you'll see in older videos and blog posts: *headless mode* is now **non-interactive mode**; *slash commands* are now **commands**; *custom commands* became **skills**; *routines* are now **cloud scheduled tasks**; the *`Task` tool* is now the **`Agent` tool**.

## Hands-on example

Feel the difference on your `~/loop-demo` copy. Start clean: `git checkout . && git clean -fd`.

**1. Dictate.** Start `claude`:

```text
Open text_utils.py. Under reading_time, add a function called excerpt that takes text and n.
Return text[:n] + "...".
```

Run `git diff`. Claude did exactly what you said. Now think: what happens when the text is shorter than `n`? When the cut lands in the middle of a word? You didn't say, so it didn't handle them. Undo with `git checkout .`.

**2. Delegate.** Run `/clear`, then:

```text
Blog post cards need a short excerpt of the post text, at most n characters.
Add excerpt(text, n) to text_utils.py. It shouldn't cut a word in half, and shouldn't
add "..." when nothing was cut. Add tests for those cases in test_text_utils.py
and show me the test run.
```

**What you should see:** Claude reads the existing code and tests, follows their style, handles the edge cases you named (and may raise others), and shows you a passing test run. You gave a goal, context ("blog post cards"), constraints and a definition of done, but not a single step.

**3. Meet your tutors.** In the same session:

```text
/powerup
```

Do the first lesson or two. Then ask Claude a question about itself:

```text
How do I make Claude Code ask before running any git push in this project?
```

Compare its answer with what you learned in [0.4](../04-deterministic-vs-model-followed-rules/README.md).

## Use cases

| Situation | A delegating prompt |
| --- | --- |
| Bug with a known symptom | "Exports time out for accounts with more than 10k rows. Start in `src/export/`. Reproduce it in a test first, then fix it." |
| New feature, clear scope | "Add CSV import to the contacts page, following the pattern of the existing JSON import. No new dependencies. Done when the import tests pass and `pnpm typecheck` is clean." |
| New feature, fuzzy scope | "I want team invites but haven't thought it through. Interview me until you could write the spec, then write it to SPEC.md." |
| Understanding code | "How does a request get authenticated, from the router to the database? Point me to the key files." |
| Cleanup | "Remove dead code in `src/legacy/` that nothing imports. Prove it with a search and a full test run before and after." |

## Common mistakes

- **Dictating steps out of habit** → slower work, and Claude repeats your mistakes. **Fix:** state the goal and the reason; let Claude choose the steps.
- **Confusing delegation with vagueness** → "make it better" leaves Claude to guess (cause 1 in [0.5](../05-why-sessions-go-wrong/README.md)). **Fix:** be specific about the outcome: symptom, location, done.
- **Leaving out "done"** → Claude stops at "looks right" (cause 2). **Fix:** end prompts with a check: a test, a command, an observable behaviour.
- **Restarting instead of refining** → a perfectly good half-solution thrown away. **Fix:** say what's wrong and continue; restart only after two failed corrections.
- **Trying to delegate a decision you haven't made** → Claude makes it for you, silently. **Fix:** use the interview prompt, or decide first.

## Senior-engineer tips

- **Write the prompt you'd write for a strong new hire.** They're smart and fast but missing the history. Give them what they can't find out themselves, and no more.
- **Spend your words on "done".** One line of precise acceptance criteria is worth a paragraph of instructions.
- **Say why.** "Make emails case-insensitive *because signups create duplicate accounts*" lets Claude find the other places that cause duplicates.
- **Delegate exploration too.** "Investigate and tell me the options with trade-offs, don't change anything" is a delegation, and often the best first prompt for a hard problem.
- **Own the review, always.** Delegation moves your effort from writing to judging. Read the diff like you'd read a colleague's PR.

## Try it yourself

- [ ] Do the hands-on example and list two things the delegated version handled that the dictated one didn't. *(done when: two items in your notes)*
- [ ] Take three prompts you've written recently (to Claude or any AI tool) and rewrite each in the goal + context + constraints + done shape. *(done when: three rewrites)*
- [ ] Run `/powerup` and finish the first lessons. *(done when: you've completed at least two)*
- [ ] Ask Claude Code two questions about itself, and check one answer against the official docs. *(done when: you've found the matching docs page)*

## Check your understanding

1. What's the difference between dictating and delegating?
2. "Look at token refresh in `src/auth/`": is that dictating? Why or why not?
3. Name the four parts of a well-delegated prompt.
4. When is a vague prompt perfectly fine?
5. You want a feature but aren't sure how it should work. What does the docs' interview prompt do, and what should you do once the spec is written?

<details>
<summary>Answers</summary>

1. Dictating gives Claude the steps; delegating gives it the goal, context and definition of done and lets it choose the steps.
2. No. It's context: a pointer to where to start. It doesn't tell Claude what to type or which commands to run.
3. Goal, context, constraints and done.
4. When you're exploring rather than fixing or building something specific, e.g. "what would you improve in this file?"
5. Claude asks you questions (often multiple choice) until the answers add up to a spec, then writes it to `SPEC.md`. Start a fresh session and build from the spec, so the build begins with a clean context and a written definition of done.

</details>

## Quick reference

| Item | What it's for |
| --- | --- |
| Goal + context + constraints + done | The shape of a well-delegated prompt |
| `@path` | Point Claude at a file or folder |
| "be ambitious: …" | Ask for the complete version, not the minimum |
| "Interview me until you could write the spec, then write it to SPEC.md." | Turn a fuzzy idea into a spec |
| "That's not quite right. The issue is …" | Refine instead of restarting |
| `/powerup` | Interactive lessons with animated demos |
| `/init` | Generate a starter `CLAUDE.md` |
| `/doctor` | Run a setup checkup |
| `continue` | Resume a run that stopped short |

## Sources

**Official docs:**

- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): "Delegate, don't dictate", "It's a conversation", "Ask Claude Code for help"
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Write a specific prompt", "Brainstorm with Claude first", "What you can stop doing"
- [Glossary](https://code.claude.com/docs/en/glossary.md): all glossary definitions and renamed terms
- [Commands](https://code.claude.com/docs/en/commands.md): `/powerup`, `/init`, `/doctor`

**Video companion (Udemy):** lecture 15 (Prompt & Context Engineering).

---

[⬅ Why sessions go wrong](../05-why-sessions-go-wrong/README.md) · [⬆ Phase 0](../README.md) · [Phase 1: Install, interfaces and sessions ➡](../../01-install-interfaces-sessions/README.md)
