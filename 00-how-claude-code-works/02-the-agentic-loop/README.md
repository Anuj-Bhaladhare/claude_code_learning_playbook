# 0.2 The agentic loop

> **Phase 0 · How Claude Code works** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Every task runs through a loop of three phases: **gather context → take action → verify results**. Claude repeats it until the task is done.
- The phases **blend together and adapt** to the task. A question may only need context; a bug fix cycles through all three many times.
- **You are part of the loop.** Press `Esc` to stop Claude now. Type a message and press `Enter` to **queue** a correction that Claude reads without being stopped.
- A **session** is one conversation, tied to the folder you started in. Each new session starts with a fresh context window and doesn't remember the last one.
- The **context window** holds everything Claude can see right now. It fills up as you work, and Claude compacts it automatically. Persistent rules belong in `CLAUDE.md`, not in an early message.

## What it is

**In plain English:** the agentic loop is the way Claude Code works on a task. It is the same way a careful developer works: look around, make a change, check it worked, and repeat.

**From the official docs:**

> "When you give Claude a task, it works through three phases: **gather context**, **take action**, and **verify results**. These phases blend together. Claude uses tools throughout, whether searching files to understand your code, editing to make changes, or running tests to check its work."

| Phase | What Claude does | Typical tools |
| --- | --- | --- |
| **Gather context** | Works out what's going on: which files matter, what the code does, what's failing | Search files, read files, run a failing test, read git state |
| **Take action** | Makes a change toward the goal | Edit or create files, run commands |
| **Verify results** | Checks whether the change worked | Run tests, a build, a typecheck or a linter; read the output |

Two parts power the loop. The docs call them **models that reason** and **tools that act**:

> "Tools are what make Claude Code agentic. Without tools, Claude can only respond with text. With tools, Claude can act [...] Each tool use returns information that feeds back into the loop, informing Claude's next decision."

That last sentence is the key. **The result of each action decides the next action.** That is the "loop" in the agentic loop.

## Why it matters

Understanding the loop explains almost every good and bad session you'll have.

**A session that goes well.** You ask Claude to fix a failing test. It runs the test, reads the error, finds the function, fixes it, runs the test again and sees it pass. Every phase had what it needed, so the loop closed on its own.

**A session that goes badly.** You ask Claude to "make the signup page better". It gathers some context, makes changes, and then has nothing to verify against: "better" isn't a check. It stops at "looks right to me". Or it starts down the wrong path, you notice at minute one, and you say nothing until minute ten.

Most problems are a **broken phase**:

| Symptom | Broken phase | Fix (and where you'll learn it) |
| --- | --- | --- |
| Claude edits the wrong files or guesses how things work | Gather context: it couldn't see what it needed | Point it at files, write `CLAUDE.md` (Phase 2) |
| Claude says "done" but the thing doesn't work | Verify: there was no check to run | Give it a test or command that defines done (Phase 4) |
| Claude goes in the wrong direction for a long time | You: you didn't steer | `Esc`, or queue a correction (this step) |

The syllabus calls these "the four causes of a bad session". Step [0.5 Why sessions go wrong](../05-why-sessions-go-wrong/README.md) covers all four.

## How it works

### The loop, step by step

This diagram follows the one in the docs: your prompt leads to gathering context, taking action and verifying results, repeating until the task is complete. You can interrupt at any point.

```mermaid
flowchart LR
    P([Your prompt]) --> G[Gather context]
    G --> A[Take action]
    A --> V[Verify results]
    V -->|not done yet| G
    V -->|done| D([Report back to you])
    U{{You: Esc or a queued message}} -.->|interrupt or steer| G
    U -.-> A
    U -.-> V
```

The docs walk through what happens when you say *"fix the failing tests"*. Claude might:

1. Run the test suite to see what's failing. *(gather context)*
2. Read the error output. *(gather context)*
3. Search for the relevant source files. *(gather context)*
4. Read those files to understand the code. *(gather context)*
5. Edit the files to fix the issue. *(take action)*
6. Run the tests again to verify. *(verify results)*

If step 6 still fails, the new error becomes context and the loop goes round again. In a real session it often loops several times.

### The phases blend and adapt

The three phases are not fixed stages that run once in order. The docs say:

> "The loop adapts to what you ask. A question about your codebase might only need context gathering. A bug fix cycles through all three phases repeatedly. A refactor might involve extensive verification. Claude decides what each step requires based on what it learned from the previous step, chaining dozens of actions together and course-correcting along the way."

| Your task | What the loop looks like |
| --- | --- |
| "How does auth work in this app?" | Almost all **gather context**. No action, nothing to verify. |
| "Fix this bug" | All three phases, several times |
| "Rename `User` to `Account` everywhere" | A little context, a lot of action, and lots of **verify** (tests after each batch of edits) |
| "Add a dark mode toggle" | Context, then action and verify loops, ideally ending with a look at the real UI |

Notice the pattern. **The loop can only verify if a check exists.** If your project has no tests, no typecheck and no lint, the verify phase has nothing to run. That is why Phase 4 has you set up a check before Claude writes any code.

### You are part of the loop: interrupt and steer

The docs: *"You're part of this loop too. You can interrupt at any point to steer Claude in a different direction, provide additional context, or ask it to try a different approach."*

You have two main controls.

**1. `Esc`: stop now.**

> "Press `Esc` to stop Claude immediately. The running tool call is canceled and Claude waits for your next instruction."

Claude keeps the work done so far. Use it when Claude is clearly heading the wrong way, for example editing a file you didn't want touched.

**2. Type and press `Enter`: queue a correction without stopping.**

> "Type a correction and press `Enter` without stopping Claude. The message shows as queued in the conversation. If Claude is running tool calls, it reads the message as soon as those calls finish, within the same turn, and adjusts before its next step."

Use it when Claude is broadly right and only needs extra information: *"also check the tests in `tests/integration`"*, or *"don't change the public API"*.

**Other keys around steering** (from the Interactive mode docs):

| Key | What it does |
| --- | --- |
| `Esc` | Interrupt Claude, or close a dialog. On a permission prompt, `Esc` declines the action. If you have messages queued, they're sent next. |
| `Esc` `Esc` | With text in the input: clears your draft (`Up` recalls it). With an empty input: opens the **rewind** menu ([1.6](../../01-install-interfaces-sessions/06-checkpointing-and-rewind/README.md)). |
| `Up` (from the first line of the input) | Takes back your queued messages before they're sent. |
| `Ctrl+Enter` | Sends queued messages right away. Needs Claude Code v2.1.275 or later. |
| `Ctrl+C` | Interrupts a running operation. If nothing is running, the first press clears the input and a second press exits Claude Code. |

**Which to use:**

| Situation | Use |
| --- | --- |
| Claude is going the wrong way | `Esc`, then a clear new instruction |
| Claude is going the right way but missing a fact | Type it and press `Enter` (queued) |
| Claude is about to run something you don't want | `Esc` (on a permission prompt, `Esc` declines it) |
| The attempt went wrong and you want the files back | `Esc` `Esc` on an empty input to open rewind |
| Corrections aren't working | Stop and start fresh with a better prompt (Phase 4) |

### Sessions at a glance

A **session** is one conversation with Claude Code. From the docs:

- **It's tied to a folder.** "Each Claude Code conversation is a session tied to your current directory."
- **It's saved on your machine.** Every message, tool use and result is written to a file under `~/.claude/projects/`. That is what makes resuming, rewinding and forking possible.
- **Sessions are independent.** "Each new session starts with a fresh context window, without the conversation history from previous sessions." To carry knowledge between sessions, Claude uses **auto memory** and **`CLAUDE.md`** (Phase 2).
- **You can go back to one.** `claude --continue` or `claude --resume` reopens a session and adds to it. `/branch` or `--fork-session` copies it into a new session and leaves the original unchanged. [1.5 Managing sessions](../../01-install-interfaces-sessions/05-managing-sessions/README.md) covers this.

The practical rule: **one task, one session.** A new task usually deserves a fresh start.

### The context window at a glance

The **context window** is everything Claude can "see" at this moment. The docs:

> "Claude's context window holds your conversation history, file contents, command outputs, CLAUDE.md, auto memory, loaded skills, and system instructions. As you work, context fills up."

Every loop adds to it. Each file read, each test run and each message goes in.

```mermaid
flowchart LR
    S["Start of session<br/>system instructions,<br/>CLAUDE.md, memory"] --> W["While working<br/>+ your messages<br/>+ files read<br/>+ command output"] --> C["Getting full<br/>auto-compaction<br/>summarises history"]
```

When it gets full, Claude Code **compacts** it: it replaces the conversation with a summary. The docs warn: *"The summary keeps your requests and key code snippets, but detailed instructions from early in the conversation may be lost."*

Three habits follow from this:

1. **Put rules that must last in `CLAUDE.md`**, not in your first message of the session.
2. **Run `/context`** to see what's using space.
3. **You can steer compaction.** Run `/compact` with a focus, e.g. `/compact focus on the API changes`, or add a "Compact Instructions" section to `CLAUDE.md`.

Phase 3 goes deeper: what each read costs, and why a focused session is cheaper and better.

## Hands-on example

Watch a real loop on a tiny project with one deliberate bug: [examples/loop-demo/](examples/loop-demo/). It needs only Python 3.

**1. Copy the demo somewhere outside this playbook and make it a git repo.** Git lets you see exactly what Claude changed.

```bash
cp -r examples/loop-demo ~/loop-demo
cd ~/loop-demo
git init -q && git add . && git commit -qm "start"
python3 -m unittest
```

```text
Ran 5 tests in 0.001s

FAILED (failures=1)
```

**2. Start Claude Code and give it a goal, not instructions.**

```bash
claude
```

```text
fix the failing tests
```

**3. Watch, and label each action** as Claude works. You should see something like this. The exact order and wording will differ.

| Claude does | Phase |
| --- | --- |
| Runs `python3 -m unittest` and reads the failure (`'Hello-World' != 'hello-world'`) | Gather context |
| Reads `text_utils.py` | Gather context |
| Edits `slugify` so the slug is lowercase | Take action |
| Runs the tests again and sees `OK` | Verify results |
| Tells you what was wrong and what it changed | Report back |

Claude may ask your permission before running a command or editing a file. That's normal; approve it. Phase 2 covers permissions.

**4. Check its work yourself.**

```bash
git diff
python3 -m unittest
```

**5. Practise steering.** Run `git checkout .` to undo the fix, start a new session with `claude`, and ask again. This time, while Claude is working, type this and press `Enter`:

```text
also add a test for a title with numbers, like "Top 10 Tips"
```

The message shows as queued. Claude picks it up after its current tool call and adds the test without starting over. Then try `Esc` mid-task and see that Claude stops and waits.

## Use cases

| Situation | How the loop helps | Your part |
| --- | --- | --- |
| A failing CI run | Claude runs the tests, reads the errors, fixes and re-runs | Make sure it can run the same command CI runs |
| Exploring a new codebase | The loop stays in "gather context" and answers questions | Ask specific questions; check one answer yourself |
| A refactor across many files | Edit-then-verify cycles keep the tests green as it goes | Make sure the tests exist **before** the refactor |
| A bug you can describe but not locate | Context gathering does the searching for you | Give the symptom and where you saw it |
| A half-right attempt | Queue a correction instead of starting over | Say what's wrong, specifically |

## Common mistakes

- **Giving a task with no way to verify it** → Claude stops at "looks right", and you find the bug later. **Fix:** say what "done" means as a check: *"…and the tests in `tests/auth` pass."*
- **Waiting too long to steer** → ten minutes of work in the wrong direction, plus a cluttered context. **Fix:** watch the first minute; press `Esc` early, or queue a correction.
- **Pressing `Esc` when a queued message would do** → you lose momentum on work that was mostly right. **Fix:** if the direction is right, type the extra fact and press `Enter`.
- **Putting important rules only in the first message** → after compaction they may be lost, and the next session never sees them. **Fix:** move lasting rules into `CLAUDE.md`.
- **Doing several unrelated tasks in one long session** → the context fills with old work that doesn't help the new task. **Fix:** one task, one session.

## Senior-engineer tips

- **Design for the verify phase.** Before delegating, ask yourself: *"What command will tell Claude it's done?"* If you can't answer, write that check first. This single habit improves results more than any prompting trick.
- **Read the loop, not just the answer.** The tool calls show you how Claude reasons: which files it opened, which commands it ran. If it never ran the tests, its "done" means less.
- **Steer with facts, not frustration.** "That's wrong, try again" gives the loop nothing new. "The bug is in session handling, not the login form" gives it context.
- **Let the loop run on tasks it can verify, and stay close on tasks it can't.** Well-tested backend code can run for a while unattended. UI work and anything touching production need you watching.
- **Treat the context window like a working desk.** Clear it between tasks. A tidy desk makes a better, cheaper session.

## Try it yourself

- [ ] Do the hands-on example with `loop-demo`. Write down every action Claude took and label it gather, act or verify. *(done when: the list exists and the tests pass)*
- [ ] On your practice project, give Claude a question-only task, such as *"how is a user created, from the API down to the database?"*. Note which phases it used. *(done when: you can explain why it never took action)*
- [ ] Practise both steering controls in one session: queue one correction with `Enter`, then stop Claude once with `Esc` and redirect it. *(done when: you've seen a message marked as queued and seen Claude stop)*
- [ ] Run `/context` at the start of a session and again after a task. *(done when: you can name two things that grew)*

## Check your understanding

1. What are the three phases of the agentic loop, and what decides what Claude does next?
2. A question about your codebase usually uses only one phase. Which one, and why?
3. What's the difference between pressing `Esc` and typing a message and pressing `Enter` while Claude works?
4. You told Claude a rule in your first message, and two hours later it stopped following it. What probably happened, and what's the fix?
5. You start a new session. Does Claude remember yesterday's conversation? Where should knowledge that must last go instead?

<details>
<summary>Answers</summary>

1. Gather context, take action, verify results. The result of each tool use: it "feeds back into the loop, informing Claude's next decision."
2. Gather context. A question needs information, not changes, so there's nothing to act on or verify.
3. `Esc` stops Claude immediately and cancels the running tool call; Claude waits for you. A queued message doesn't stop Claude: it reads the message after its current tool calls finish and adjusts its next step.
4. The context was probably compacted, and the summary dropped the detailed early instruction. Put lasting rules in `CLAUDE.md`.
5. No: each new session starts with a fresh context window. Lasting knowledge goes in `CLAUDE.md` (written by you) or auto memory (saved by Claude).

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Gather → act → verify | The three phases of every task; repeated until done |
| `Esc` | Stop Claude now; keep the work done so far |
| Type + `Enter` while Claude works | Queue a message; Claude reads it after the current tool calls |
| `Up` (first line of input) | Take back queued messages |
| `Ctrl+Enter` | Send queued messages now (v2.1.275+) |
| `Esc` `Esc` (empty input) | Open the rewind menu |
| `Ctrl+C` | Interrupt; on an empty prompt, press twice to exit |
| `/context` | See what's using the context window |
| `/compact <focus>` | Summarise the conversation, keeping what you name |
| `claude --continue` / `--resume` | Reopen a previous session |
| `~/.claude/projects/` | Where sessions are saved locally |

## Sources

**Official docs:**

- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): the agentic loop, sessions, the context window, interrupt and steer
- [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): `Esc`, `Esc Esc`, queued messages, `Ctrl+C`, `Ctrl+Enter`

**Video companion (Udemy):** lecture 65 (Introduction of Claude Code).

---

[⬅ What is Claude Code](../01-what-is-claude-code/README.md) · [⬆ Phase 0](../README.md) · [The harness and its tools ➡](../03-the-harness-and-tools/README.md)
