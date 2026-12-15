# 4.6 Keep Claude working toward a goal

> **Phase 4 · The everyday engineering workflow** · Step 6 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- `/goal <condition>` sets a **completion condition**. Claude keeps working, turn after turn, until the condition is met, without you prompting each step.
- After every turn, a **separate small, fast model** judges the condition against the conversation. Its verdict is **not yet met** (keep going), **met** (goal cleared) or **impossible** (goal cleared with a reason).
- The evaluator **can't run commands or read files**. Write conditions Claude's own output can prove, e.g. *"`npm test` exits 0"*, and add a bound such as *"or stop after 20 turns"*.
- `/goal` shows status; `/goal clear` stops it. One goal per session. It survives `--continue` / `--resume`.
- It costs extra tokens for evaluation, and it doesn't change your permission mode. For unattended turns, combine it with auto mode.

## What it is

**In plain English:** normally Claude stops when it *thinks* the job is done. With `/goal`, you write down what "done" means, and a second judge checks after every turn. If the judge says "not yet", Claude keeps going and uses the judge's reason as guidance.

From the official docs, after each turn Claude Code sends the condition and the conversation so far to your configured small fast model, which returns one of three verdicts:

| Verdict | What happens |
| --- | --- |
| **Not yet met** | Claude keeps working, using the reason as guidance |
| **Met** | The goal clears; an "achieved" entry is recorded in the transcript |
| **Impossible** | The goal clears; a "failed" entry is recorded with the reason |

Under the hood, `/goal` is *"a wrapper around a session-scoped prompt-based Stop hook."* It's the second rung of the check ladder from [4.2](../02-best-practices-deep-dive/README.md).

## Why it matters

Long tasks often stop early. Claude fixes three of seven failing tests, writes a confident summary, and stops. You type "continue", it does two more, and stops again. You've become the loop.

`/goal` closes that gap: *"a fresh model decides completion rather than the one doing the work."* You define done once, at the start, and can step away while it works. That's exactly what migrations, test backlogs and "make every call site compile" tasks need.

## How it works

### Setting, checking and clearing

```text
/goal all tests in test/auth pass and the lint step is clean
```

- **Setting a goal starts a turn immediately**, with the condition as the instruction. A new goal replaces an active one: *"One goal can be active per session."*
- **Status:** `/goal` with no arguments shows the condition, how long it's run, turns evaluated, token spend and the evaluator's latest reason.
- **Clear:** `/goal clear` (also `stop`, `off`, `reset`, `none`, `cancel`). `/clear` also removes an active goal.
- **While it runs,** a `◎ /goal active` indicator shows the elapsed time. Each verdict appears in the transcript, and `Ctrl+O` shows the reason.

### Writing a condition that works

The evaluator only sees the conversation: it *"doesn't run commands or read files independently."* So a condition must be something **Claude's own output can demonstrate**. From the docs' guidance:

| Do | Example |
| --- | --- |
| One **measurable end state** | A test result, a build exit code, a file count, an empty queue |
| Name the **check** | "`npm test` exits 0", "`git status` is clean" |
| State **constraints** that must hold | "no other test file is modified" |
| Add a **turn or time bound** | "…or stop after 20 turns" |

**Weak vs strong:**

| Weak | Strong |
| --- | --- |
| `/goal the auth code is good` | `/goal all tests in test/auth pass, the lint step is clean, and no other test file is modified, or stop after 20 turns` |
| `/goal migrate to the new logger` | `/goal no file imports from lib/old-logger, npm test exits 0, and the typecheck is clean` |
| `/goal make it faster` | `/goal the search benchmark script reports p95 under 500ms in three consecutive runs` |

Conditions can be up to 4,000 characters. Use-case examples from the docs:
- migrating a module until call sites compile and tests pass;
- implementing a design doc until the acceptance criteria hold;
- splitting a large file until each module is under a size budget;
- working through a labelled issue backlog until the queue is empty.

### How it compares

| | Ends when | Defined in |
| --- | --- | --- |
| **Just prompting** | Claude judges the work done | Your prompt |
| **`/goal`** | A separate evaluator says the condition is met (or impossible), you clear it, or an unrecoverable error occurs | One session, typed in |
| **`Stop` hook** | Your script or prompt allows the stop | Settings; every session in scope (Phase 6) |
| **`/loop`** | You stop it or the loop ends; runs on a time interval (Phase 8) | One session |

A `Stop` hook running a script is **deterministic** ([0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md)). `/goal` is judged by a model, so it's flexible but not a guarantee.

### When things go wrong

- **No progress:** if Claude answers the evaluator several turns in a row without using a tool, Claude Code stops the loop, warns you, and keeps the goal set until your next prompt.
- **Errors you must fix clear the goal:** authentication failures, an exhausted credit balance, a context overflow compaction couldn't fix, an unavailable model. The warning starts *"Goal cleared after an unrecoverable error"*. Fix the cause, then run `/goal` again.
- **Other errors retry or pause:** you'll see `Goal still active` (retrying; it pauses after three automatic retries) or `Goal paused` (rate or usage limits, or a hook that ended the turn).
- **Background work:** while background tasks run, evaluation waits. Check-ins start after 30 minutes. In interactive sessions there are at most three idle check-ins per goal between your prompts. `CLAUDE_CODE_GOAL_CHECKIN_MINUTES` changes the interval; `0` turns check-ins off.

### Permissions, cost and resume

- **Permissions:** a goal *doesn't change your permission mode*. In Manual mode, Claude still asks before each action your settings don't allow. For unattended turns, use auto mode plus your deny rules ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md), [2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).
- **Cost:** *"Evaluation tokens are billed in addition to main-turn spend."* The evaluator uses the small fast model. A long goal can also use a lot of main-turn tokens, so watch `/goal` status and `/usage`.
- **Resume:** an active goal comes back with `claude --continue`, `--resume` or the session picker (the turn count and timer reset).
- **Scripts:** `claude -p "/goal CHANGELOG.md has an entry for every PR merged this week" --permission-mode auto`. Add `--output-format stream-json --verbose` to watch progress (Phase 8).
- **Requirements:** `/goal` is built on hooks, so it's unavailable when `disableAllHooks` is `true` or `allowManagedHooksOnly` is set in managed settings.

## Hands-on example

Use your practice project, on a branch, with tests that can run.

**1. Create a backlog to work through.** For example, a few failing tests from a spec ([4.5](../05-test-first-and-verification/README.md)), or a cleanup like this:

```text
List every place in src/ that uses console.log instead of our logger. Don't change anything yet.
```

**2. Set a measurable goal with a bound.** Switch to auto mode (or acceptEdits) first, then:

```text
/goal no file under src/ calls console.log, npm test exits 0, the typecheck is clean, and
no test file is modified, or stop after 25 turns
```

(Use your real test and typecheck commands.)

**3. Watch it work.** Look for the `◎ /goal active` indicator. After a few turns, check status:

```text
/goal
```

**What you should see:** the condition, turns evaluated, token spend, and the evaluator's latest reason (e.g. which files still need changing).

**4. Read how it decided it was done** (the syllabus exercise). When the goal clears, press `Ctrl+O` and find the final verdict and its reason. Did the transcript actually show the test and typecheck output? If not, the goal was too easy to "prove".

**5. Review the diff** as usual: `git diff --stat`, then read the changes. A goal being met doesn't replace your review.

## Use cases

| Situation | Goal |
| --- | --- |
| Make a group of failing tests pass | `all tests in tests/billing pass and no test file is modified` |
| Migrate an API across the codebase | `no file imports from <old module>, the build succeeds, tests pass` |
| Fill coverage gaps | `coverage-summary.json shows every file in src/api above 80%` |
| Implement a spec | `every "done when" item in SPEC.md is demonstrated by a command shown in the transcript` |
| Overnight docs job | `claude -p "/goal …" --permission-mode auto` (Phase 8) |

## Common mistakes

- **Vague conditions** ("the code is clean") → the evaluator can't judge them reliably. **Fix:** measurable end states with named checks.
- **Conditions the transcript can't show** → the evaluator can't read files or run commands. **Fix:** require the command and its output to appear ("`npm test` exits 0").
- **No bound** → long, expensive runs. **Fix:** add "or stop after N turns".
- **Running in Manual mode and walking away** → it waits on the first permission prompt. **Fix:** auto or acceptEdits mode, with deny rules for the never-list.
- **Treating "met" as reviewed** → the evaluator is a model judging a transcript. **Fix:** read the diff and the evidence yourself.

## Senior-engineer tips

- **A goal is a contract.** Write it as you'd write acceptance criteria for a contractor: observable, specific, bounded.
- **Add constraints that prevent cheating.** "No test file is modified" and "no new dependencies" keep the shortest path to "met" honest.
- **Use `/goal` for long, checkable work, not for judgement calls.** Design decisions still belong in the spec and plan.
- **Pair it with deterministic checks for what matters most.** A `Stop` hook that runs the typecheck can't be argued with; `/goal` adds flexible, task-specific conditions on top.
- **Watch the first few turns.** Like any long run, the first minutes tell you whether the direction is right. Clear and restate the goal if not.

## Try it yourself

- [ ] Use `/goal` once on a longer task and read how it decided it was done (the syllabus exercise for this phase). *(done when: you've read the final verdict reason with `Ctrl+O`)*
- [ ] Rewrite one weak goal into a strong one with a check, a constraint and a bound. *(done when: both versions are in `NOTES.md`)*
- [ ] Check `/goal` status mid-run and note the token spend. *(done when: you've compared it with `/usage`)*

## Check your understanding

1. Who decides whether a goal is met, and what can that evaluator see?
2. What are the three possible verdicts, and what happens after each?
3. Why is "`npm test` exits 0" a better condition than "the tests are fine"?
4. How do you check a goal's status, and how do you stop it?
5. Does setting a goal change your permission mode?

<details>
<summary>Answers</summary>

1. A separate small fast model, after every turn. It sees the condition and the conversation; it doesn't run commands or read files.
2. Not yet met (Claude keeps working, guided by the reason); met (goal clears, achieved entry); impossible (goal clears, failed entry with the reason).
3. It's a measurable check that Claude's output (the command and its result) can demonstrate in the transcript, which is all the evaluator can see.
4. `/goal` with no arguments shows status; `/goal clear` (or `stop`, `off`, `reset`, `none`, `cancel`) stops it. `/clear` also removes it.
5. No. Use auto mode (plus deny rules) if you want turns to run without prompts.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/goal <condition>` | Set a goal and start working |
| `/goal` | Status: condition, duration, turns, tokens, latest reason |
| `/goal clear` | Stop (aliases `stop`, `off`, `reset`, `none`, `cancel`) |
| `◎ /goal active` | Indicator while a goal runs |
| `Ctrl+O` | See each verdict's reason |
| "…or stop after N turns" | Bound the run |
| `CLAUDE_CODE_GOAL_CHECKIN_MINUTES` | Check-in interval while background work runs (`0` = off) |
| `claude -p "/goal …" --permission-mode auto` | Run a goal non-interactively |

## Sources

**Official docs:**

- [Keep Claude working toward a goal](https://code.claude.com/docs/en/goal.md): comparison with other approaches, setting, writing conditions, status, clearing, resume, non-interactive use, evaluation, errors, check-ins, cost, requirements
- [Best practices](https://code.claude.com/docs/en/best-practices.md): `/goal` as a check
- [Manage costs effectively](https://code.claude.com/docs/en/costs.md): goal check-ins as background usage

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Test first and verify](../05-test-first-and-verification/README.md) · [⬆ Phase 4](../README.md) · [Prompting habits and the prompt library ➡](../07-prompting-habits/README.md)
