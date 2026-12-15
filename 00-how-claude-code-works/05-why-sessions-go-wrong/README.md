# 0.5 Why sessions go wrong

> **Phase 0 · How Claude Code works** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The docs say a session that doesn't go as expected is "almost always" one of **four causes**:
  1. **Missing information:** Claude lacks something it can't learn from the repo.
  2. **No check:** Claude had no way to tell whether it was really done.
  3. **An unenforced rule:** something that must never (or always) happen was only written as a prompt.
  4. **A costly default:** the result was right, but it took more time, tokens or permission prompts than it was worth.
- Each cause has its own fix: **tell Claude what it can't see**, **give it a check to run**, **enforce the rule**, or **change a default**.
- Diagnose before you re-prompt. "Try again" fixes none of the four.
- Steering rule from the docs: watch the first minute, press `Esc` when Claude drifts, and **after two failed corrections, `/clear` and write a better prompt**.

## What it is

**In plain English:** when Claude Code gives you a bad result, it feels random, but it usually isn't. The official Best practices page sorts nearly every bad session into four causes. Learn to name the cause and you'll know the fix.

From the docs: *"When a session doesn't go the way you expected, it's almost always one of these:"*

| # | Cause, in the docs' words | Short name | Fix |
| --- | --- | --- | --- |
| 1 | "Claude built something different from what you had in mind, or it has to rediscover the same fact at the start of every session. It's missing information it can't get from reading the repo." | Missing information | Tell Claude what it can't see |
| 2 | "Claude said it was done and it wasn't quite, usually because it had no way to check its own work." | No check | Give Claude a check to run |
| 3 | "Claude did something that must never happen in this repo, or skipped a step that must always happen. A prompt alone can't guarantee either of those." | Unenforced rule | Enforce the rules that can't have exceptions |
| 4 | "Claude got it right, but it took more time, tokens, or permission prompts than the task was worth." | Costly default | Change a default |

Each cause maps onto something you've already learned:

| Cause | Where it breaks | Earlier step |
| --- | --- | --- |
| Missing information | The **gather context** phase of the loop | [0.2](../02-the-agentic-loop/README.md) |
| No check | The **verify results** phase of the loop | [0.2](../02-the-agentic-loop/README.md) |
| Unenforced rule | A guarantee put on the model side instead of the harness side | [0.4](../04-deterministic-vs-model-followed-rules/README.md) |
| Costly default | The harness settings: mode, model, effort, context | [0.3](../03-the-harness-and-tools/README.md) |

## Why it matters

When a session goes wrong, the instinct is to type *"no, that's wrong, try again"*. That adds a failed attempt to the conversation and nothing else. Claude now has the same missing information, the same lack of a check, and one more confusing example to re-read.

The docs are direct about this: *"If you've corrected the same thing twice and it's still wrong, a third correction mostly adds to a conversation that already contains two failed attempts for Claude to keep re-reading."*

Naming the cause turns frustration into a specific fix, and often into a **permanent** fix (a `CLAUDE.md` line, a test, a hook) so the same failure doesn't come back next week.

## How it works

### Cause 1: missing information

**Symptoms:** Claude builds something different from what you pictured. It uses the wrong library. It asks the same question, or rediscovers the same fact, at the start of every session.

**Why it happens:** Claude can read your code, but some things aren't in the code. The docs give examples:

- "A decision your team made in a meeting"
- "A deploy process that lives in one person's head"
- "The environment variable your integration tests need"

**The fix: tell Claude what it can't see.**

- **Write a specific prompt.** Examples from the docs:

  | Instead of | Try |
  | --- | --- |
  | *"fix the login bug"* | *"users report login fails after the session times out. look at token refresh in src/auth/, write a failing test that reproduces it, then fix it"* |
  | *"add a calendar widget"* | *"follow the pattern in HotDogWidget.php and build a calendar widget that lets you pick a month and page between years. no new libraries"* |

- **Hand over evidence instead of describing it:** type `@` and a file path, paste a screenshot, or pipe output in: `cat error.log | claude -p "what's going on here"`.
- **Write lasting facts down** in `CLAUDE.md` (Phase 2). The docs' test for what belongs there: *"1. Could it find this by reading the code? 2. Would it actually go and look? If both are yes, leave it out."*

### Cause 2: no check

**Symptoms:** Claude says "done", but it isn't. The feature half-works, an edge case is missing, or the UI is broken.

**Why it happens:** the docs say: *"Claude stops when the work looks done. If it has nothing to run that tells it whether the work actually is done, 'looks done' is all it has to go on. In practice that makes you the test suite."*

**The fix: give Claude a check to run.** *"Give Claude something it can run that comes back pass or fail. Once it has that, it can keep going on its own and you don't have to watch."* The docs list ways to do it, from least to most enforced:

| Level | How | Covered in |
| --- | --- | --- |
| In the prompt | *"run the auth tests after, and keep going until they pass"* | Phase 4 |
| As a goal | `/goal all tests in tests/auth pass and lint is clean` | [4.6](../../04-everyday-engineering-workflow/06-the-goal-command/README.md) |
| As a `Stop` hook | A script that sends Claude back to work if it exits with code 2 | [6.3](../../06-extending-claude-code/03-hooks/README.md) |
| By someone else | `/code-review` reviews the diff in a fresh subagent | [5.1](../../05-review-prs-and-security/01-local-code-review/README.md) |

And always **ask for evidence**: *"the command it ran and its output, or the screenshot. 'All tests pass' on its own tells you very little."*

### Cause 3: an unenforced rule

**Symptoms:** Claude touched something it must never touch (a secret, a migration, generated code), or skipped something that must always happen (formatting, a license header).

**Why it happens:** the rule lived only in a prompt or `CLAUDE.md`, where it's a guideline the model weighs, not a guarantee.

**The fix:** *"If something has to happen every time, make it a hook, a deny rule, or a managed setting."* This is the whole of [step 0.4](../04-deterministic-vs-model-followed-rules/README.md).

### Cause 4: a costly default

**Symptoms:** the result was fine, but the session was slow, used a big share of your plan, or interrupted you with permission prompts every few seconds.

**Why it happens:** the defaults are tuned for typical work, and your task wasn't typical. The docs list the main defaults at the time of writing:

- "Interactive terminal and VS Code sessions start in auto mode."
- "It runs Claude Opus 5.5 at medium effort on most plans and providers."
- "It delegates work to subagents when it sees a reason to."
- "It compacts the conversation as it grows."

**The fix: change a default, but only when it's actually costing you.** *"The defaults are good enough to leave alone until a task costs more time, tokens, or interruptions than it should. When that happens, run `/usage` in the session to see where it went."* Common adjustments:

| Problem | Adjustment | Covered in |
| --- | --- | --- |
| Overthinking a simple back-and-forth | `/effort low` | [3.3](../../03-context-models-and-cost/03-models-and-effort/README.md) |
| Missing subtle cases on a hard change | `/effort high` or `/effort xhigh` | [3.3](../../03-context-models-and-cost/03-models-and-effort/README.md) |
| Routine work on a big model | A cheaper model, e.g. `/model sonnet` | [3.3](../../03-context-models-and-cost/03-models-and-effort/README.md) |
| Old tasks bloating the context | `/clear` between unrelated tasks; *"It costs nothing"* | [3.1](../../03-context-models-and-cost/01-the-context-window/README.md) |
| Too many permission prompts | A different permission mode or `allow` rules | [2.6](../../02-memory-and-configuration/06-permission-modes/README.md) |

### Diagnosing a session

```mermaid
flowchart TD
    S[The session went wrong] --> A{Was the result right?}
    A -->|Yes, but too slow, costly<br/>or full of prompts| C4[Cause 4: costly default<br/>run /usage, change a default]
    A -->|No| B{Did it break a<br/>must-never or<br/>must-always rule?}
    B -->|Yes| C3[Cause 3: unenforced rule<br/>hook, deny rule or managed setting]
    B -->|No| D{Did it say done<br/>when it wasn't?}
    D -->|Yes| C2[Cause 2: no check<br/>give it something that passes or fails]
    D -->|No: it built the<br/>wrong thing| C1[Cause 1: missing information<br/>specific prompt, evidence, CLAUDE.md]
```

A session can have more than one cause. Fix the one that cost you most first.

### Steering: the habit that prevents most of this

From the docs' "Steer the session" section:

> "Watch the first minute, press `Esc` the moment Claude drifts, and after two failed corrections run `/clear` and write a better prompt instead of a third."

- `Esc` *"stops Claude mid-action and keeps everything up to that point."*
- `/rewind`, or `Esc` twice on an empty prompt, opens the rewind menu. That *"makes it low-risk to try the bolder approach first and rewind if it doesn't work out."*
- `/clear` plus *"one new prompt that folds in what you learned works better almost every time."*

### Outdated advice you can drop

You'll find old tips online. The docs list some that no longer apply:

| Old advice | Why it's gone (from the docs) |
| --- | --- |
| Add IMPORTANT or ALL CAPS to instructions Claude keeps missing | "Piling on emphasis mostly makes Claude over-apply the rule." Fix the cause instead. |
| Write "think hard", "be thorough" in the prompt | These are ordinary text now; use the effort setting. |
| Tell Claude "keep going, don't be lazy" | If a run stops short, just say `continue`. |
| Describe your architecture and file layout in `CLAUDE.md` | "Claude reads the repo itself." |
| Delegate to a subagent for a better answer | A subagent on the same task doesn't make the answer better. |

## Hands-on example

Reproduce **cause 2 (no check)** on purpose, then fix it. Use your `~/loop-demo` copy from [step 0.2](../02-the-agentic-loop/README.md). Start from a clean state: `git checkout . && git clean -fd`.

**1. Ask with no check.** Start `claude` and type:

```text
add a word_count function to text_utils.py
```

**What to look for:** does Claude write a test? Does it run anything? Does it decide on its own what counts as a word (`"don't"`? `"--"`? an empty string?)? Whatever it does, *it* chose what "done" meant. Run `git diff` and note what you got, then undo it with `git checkout .`.

**2. Ask with a check.** Run `/clear`, then:

```text
Add word_count(text) to text_utils.py. Words are runs of letters or digits, so "don't stop" is 3 words
and "--" is 0. First add tests for those two cases and an empty string to test_text_utils.py,
run python3 -m unittest and show me they fail. Then implement it, run the tests again,
and show me the output.
```

**What you should see:** a failing test run, then an implementation, then a passing run, with the output shown to you. This time **you** defined done, and Claude proved it.

**3. Compare.** Which version would you trust without reading every line? That difference is cause 2.

## Use cases

Practise diagnosing. Name the cause for each scenario (answers in the quiz below).

| # | Scenario |
| --- | --- |
| A | Every new session, Claude runs `npm test`, but your project uses `pnpm test:unit` |
| B | Claude reports "the form validation works now". In the browser, the error message never shows |
| C | Claude ran `prisma migrate reset` on your dev database and wiped your seed data, although your `CLAUDE.md` says not to |
| D | Renaming one variable across three files took 12 minutes and a big chunk of your weekly usage |
| E | You asked for "a better README", and Claude rewrote the whole thing in a style your team doesn't use |
| F | You've corrected Claude's approach to caching twice, and it's still wrong |

## Common mistakes

- **Correcting without diagnosing** → "try again" repeated three times, with the same result. **Fix:** name the cause first, then apply its fix.
- **Making a third correction** → the context fills with failed attempts. **Fix:** `/clear`, then one better prompt that includes what you learned.
- **Fixing the symptom only for today** → the same failure next week. **Fix:** make the fix permanent: a `CLAUDE.md` line (cause 1), a test (cause 2), a hook or deny rule (cause 3).
- **Changing defaults pre-emptively** → you spend time tuning model and effort before anything went wrong. **Fix:** leave defaults alone until `/usage` shows a real cost.
- **Blaming the model for cause 3** → "Claude is unreliable" when the rule was never enforced. **Fix:** enforce guarantees in the harness.

## Senior-engineer tips

- **Do a 30-second post-mortem on every bad session.** Which of the four causes was it? Write the answer down. Patterns appear within a week.
- **Make fixes permanent.** The docs: *"A repeated mistake or a recurring review comment is a CLAUDE.md edit, not a one-off correction in chat."*
- **Cause 2 is the cheapest to prevent.** A check that exists *before* the work starts prevents most "done but not done" moments. Phase 4 builds your whole workflow around it.
- **Prefer rewind over arguing.** Try the bold approach, and if it fails, rewind and try another, rather than patching a bad attempt.
- **Be honest about cause 1.** Often the missing information is something *you* never decided. If you can't write the spec, Claude can't build it.

## Try it yourself

- [ ] Do the hands-on example and compare the two results. *(done when: you can name what Claude decided on its own in step 1)*
- [ ] Start a session log in your `NOTES.md`. For the next five sessions on your practice project, write one line each: task, outcome, and the cause if it went wrong. *(done when: five lines)*
- [ ] Find one cause-1 fact for your practice project, something Claude can't learn from the code, and write it down for your future `CLAUDE.md`. *(done when: you've passed the docs' two-question test)*
- [ ] Practise the two-correction rule once: after a second failed correction, `/clear` and write one better prompt. *(done when: you've compared the result)*

## Check your understanding

1. Name the four causes of a bad session.
2. Which phase of the agentic loop breaks in cause 1, and which in cause 2?
3. What should you do after two failed corrections, and why?
4. When should you change a default such as the model or effort?
5. Diagnose scenarios A–F from the use-case table.

<details>
<summary>Answers</summary>

1. Missing information Claude can't get from the repo; no check to tell it when it's done; a must-never or must-always rule written as a prompt instead of enforced; a default that costs more time, tokens or permission prompts than the task is worth.
2. Cause 1 breaks **gather context**; cause 2 breaks **verify results**.
3. Run `/clear` and write one better prompt that includes what you learned. A third correction mostly adds more failed attempts for Claude to re-read.
4. Only when a task costs more time, tokens or interruptions than it should. Check `/usage` to see where it went.
5. A: cause 1 (put the exact test command in `CLAUDE.md`). B: cause 2 (no check covered the UI; ask for evidence and verify the real app). C: cause 3 (enforce with a deny rule or hook). D: cause 4 (lower effort or a cheaper model for a mechanical task). E: cause 1 ("better" wasn't defined; point at an example README or describe the style). F: steering: `/clear` and one better prompt, and the caching approach probably needs cause-1 information you haven't given.

</details>

## Quick reference

| Cause | Symptom | Fix | Tool |
| --- | --- | --- | --- |
| 1 Missing information | Built the wrong thing; rediscovers facts | Tell Claude what it can't see | Specific prompt, `@file`, screenshot, `CLAUDE.md` |
| 2 No check | Says done when it isn't | Give it a check to run | Tests in the prompt, `/goal`, `Stop` hook, `/code-review` |
| 3 Unenforced rule | Broke a never-rule, skipped an always-step | Enforce it | Hook, deny rule, managed setting |
| 4 Costly default | Right but slow, costly or noisy | Change a default | `/usage`, `/effort`, `/model`, `/clear`, permission mode |
| Steering | Drifting session | Act early | `Esc`, `/rewind`, `/clear` after two failed corrections |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): the four causes, "Tell Claude what it can't see", "Give Claude a check to run", "Enforce the rules that can't have exceptions", "Change a default", "Steer the session", "What you can stop doing"
- [Commands](https://code.claude.com/docs/en/commands.md): `/usage`, `/clear`

**Video companion (Udemy):** no dedicated lecture. Lectures 82–84 cover the context and cost side (cause 4).

---

[⬅ Deterministic vs model-followed rules](../04-deterministic-vs-model-followed-rules/README.md) · [⬆ Phase 0](../README.md) · [Delegate, don't dictate ➡](../06-delegate-dont-dictate/README.md)
