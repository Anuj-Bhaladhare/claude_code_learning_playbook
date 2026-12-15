# 4.2 Best practices, second read

> **Phase 4 · The everyday engineering workflow** · Step 2 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- You read the Best practices page in Phase 0. Now read it as a **working method**, focused on three sections: **tell Claude what it can't see**, **give Claude a check to run**, and **steer the session**.
- **What it can't see:**
  - name the file, describe the symptom, say what "fixed" looks like;
  - hand over evidence instead of describing it;
  - say "be ambitious" when you want the full version.
- **A check to run:** *"Give Claude something it can run that comes back pass or fail."* From weakest to strongest: in the prompt → `/goal` → a `Stop` hook → review by someone else. Always ask for **evidence**.
- **Steering:** watch the first minute, `Esc` when it drifts, and after two failed corrections `/clear` and write a better prompt.
- Turn this into a 30-second **pre-task checklist** and use it on every task this week.

## What it is

**In plain English:** Phase 0 explained *why* sessions go wrong. This step turns the fixes into habits you apply before and during every task. The source is the same official page, read with a different question in mind: *"What exactly do I do differently on my next task?"*

The three sections map to three moments:

| Moment | Section | The question you ask yourself |
| --- | --- | --- |
| Before you press Enter | **Tell Claude what it can't see** | "What would a new teammate need that isn't in the code?" |
| In the prompt | **Give Claude a check to run** | "What command will tell us it's done?" |
| While Claude works | **Steer the session** | "Is it still going where I want?" |

## Why it matters

Most developers read best-practice pages, agree with everything, and change nothing. The difference between a vibe coder and a senior engineer isn't knowledge of these practices. It's **applying them every single time**, especially on "small" tasks, where skipping them feels harmless and is where most rework starts.

The docs make the payoff concrete: with a check to run, *"it can keep going on its own and you don't have to watch."* Without one, *"that makes you the test suite."*

## How it works

### 1. Tell Claude what it can't see

**Write a specific prompt.** From the docs:

> "If you name the file, describe the symptom, and say what 'fixed' looks like up front, you usually save yourself a round of corrections later."

| Instead of | Try |
| --- | --- |
| *"fix the login bug"* | *"users report login fails after the session times out. look at token refresh in src/auth/, write a failing test that reproduces it, then fix it"* |
| *"add a calendar widget"* | *"follow the pattern in HotDogWidget.php and build a calendar widget that lets you pick a month and page between years. no new libraries"* |

**Hand over evidence, not descriptions.**
- `@` and a path for files;
- paste a screenshot for UI problems;
- pipe output in: `cat error.log | claude -p "what's going on here"`.

**Ask for the full version when you want it.** Claude otherwise builds the smallest thing that works:

```text
build the settings page from the mockup. be ambitious: empty and error states,
the save flow wired up, keyboard navigation, not just the layout
```

**Vague is fine for exploring.** *"what would you improve in this file?"* is fine when you're exploring: *"You'll correct a bit more as you go, and that's the trade-off."*

**Make lasting context permanent.** These all appear in the same section of the docs, and you've met them in Phase 2. Phase 6 adds the last two:
- a short `CLAUDE.md`;
- path-scoped rules;
- team procedures in skills;
- connected tools (with `gh` signed in, Claude *"will open pull requests and read review comments without any explanation from you"*).

### 2. Give Claude a check to run

> "Claude stops when the work looks done. If it has nothing to run that tells it whether the work actually *is* done, 'looks done' is all it has to go on."

**The check ladder**, from the docs, from least to most enforced:

| Level | Example | When to use it |
| --- | --- | --- |
| **In the prompt** | *"run the auth tests after, and keep going until they pass"* | Every task, by default |
| **As a goal** | `/goal all tests in tests/auth pass and lint is clean` | Longer tasks Claude should keep working on across turns ([4.6](../06-the-goal-command/README.md)) |
| **As a `Stop` hook** | A script that *"sends Claude back to work if the script exits with code 2"* | A check that must run every time Claude finishes (Phase 6) |
| **By someone else** | `/code-review` reviews the diff in a fresh subagent that hasn't seen your conversation | Before you commit or open a PR (Phase 5) |

A preview of the `Stop` hook from the docs: a typecheck that runs whenever Claude tries to stop, in `.claude/settings.json`. You'll build it properly in Phase 6.

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "pnpm tsc --noEmit 1>&2 || exit 2" }
        ]
      }
    ]
  }
}
```

**Ask for evidence.** *"Ask Claude for evidence: the command it ran and its output, or the screenshot. 'All tests pass' on its own tells you very little."*

**Check the real app.** Tests and typechecks miss UI and integration problems. The bundled `/verify` skill confirms a change *"by building, running, and observing the app"* ([4.5](../05-test-first-and-verification/README.md)).

**Review against the spec, correctness only.** The docs' prompt for an independent check:

```text
use a subagent to review the rate limiter diff against SPEC.md, check every requirement
is implemented and the listed edge cases have tests, report gaps that affect correctness
and skip style
```

> "Don't drop the `skip style` part of that prompt. A reviewer that's asked to find problems will always find *something*."

### 3. Steer the session

The docs' rule in one line:

> "Watch the first minute, press `Esc` the moment Claude drifts, and after two failed corrections run `/clear` and write a better prompt instead of a third."

| Tool | Use it when |
| --- | --- |
| `Esc` | Claude is heading the wrong way. It *"keeps everything up to that point."* |
| Queued message (type + `Enter`) | The direction is right but Claude is missing a fact ([0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md)) |
| `/rewind` | The attempt was wrong; go back and try a different approach. It *"makes it low-risk to try the bolder approach first."* |
| `/clear` + one better prompt | Two corrections failed; a third *"mostly adds to a conversation that already contains two failed attempts"* |
| `/btw` | A quick side question without adding to the history |

**Why the first minute matters:** in the first minute Claude reads files and forms a plan. If it opens the wrong files, it's building on the wrong picture. Correcting it then costs one message; correcting it after ten minutes costs a rewind.

### Outdated habits to drop

From the docs' "What you can stop doing", relevant here:
- **"think hard", "be thorough"** in prompts: use effort instead ([3.3](../../03-context-models-and-cost/03-models-and-effort/README.md)).
- **"keep going, don't be lazy":** if a run stops short, say `continue`.
- **IMPORTANT and ALL CAPS:** *"mostly makes Claude over-apply the rule."*

### The pre-task checklist

Put the three sections together into a 30-second routine. A ready-to-copy version is in [examples/pre-task-checklist.md](examples/pre-task-checklist.md):

1. **Can't see:** file or folder named? Symptom, not guess? Evidence attached? Decisions written down?
2. **Check:** a pass/fail command in the prompt? Evidence requested? `/verify` for visible changes?
3. **Steer:** watching the first minute? Exit plan ready? Git clean?

## Hands-on example

Rewrite and run three real prompts on your practice project.

**1. Take a thin prompt** you'd normally write, such as:

```text
fix the bug where the profile page is slow
```

**2. Rewrite it with the checklist:**

```text
The profile page takes about 4 seconds to load for users with many projects. Start in
@src/api/routes/profile.ts. Find the cause (I suspect an N+1 query but check), write a test
that fails when more than 3 queries run for one profile request, then fix it. Run the
profile tests and show me the command and output.
```

**3. Run it and steer.** Watch the first minute: which files does Claude open? If it heads somewhere unrelated, press `Esc` and redirect with a fact.

**4. Ask for an independent check:**

```text
use a subagent to review this diff against the task description above, report gaps that
affect correctness and skip style
```

**5. Practise the two-correction rule.** Next time a correction fails twice, `/clear` and write one prompt that includes what you learned from both attempts. Compare the result.

## Use cases

| Situation | Practice |
| --- | --- |
| Bug report from a user | Symptom + location + failing test + "show me the output" |
| UI change | Screenshot or mockup + "be ambitious" list + `/verify` |
| Long task you want to leave running | `/goal` with a pass/fail condition |
| Team keeps finding the same mistake in review | `Stop` hook or `CLAUDE.md` line (Phase 6, Phase 2) |
| Claude drifts into unrelated files | `Esc` in the first minute + one-line redirect |
| You're about to commit | `/code-review`, or a subagent reviewing against the spec with "skip style" |

## Common mistakes

- **Applying the practices only to "big" tasks** → small tasks cause most rework. **Fix:** the 30-second checklist, every time.
- **A check that isn't pass/fail** ("make sure it looks good") → Claude still stops at "looks done". **Fix:** a command, a test or a measurable condition.
- **Trusting "all tests pass"** → it might not have run them, or run the wrong ones. **Fix:** ask for the command and its output.
- **Asking a reviewer to "find problems" without "skip style"** → a flood of style nits and needless abstraction. **Fix:** correctness only, against the spec.
- **Making the third correction** → more failed attempts in context. **Fix:** `/clear` and one better prompt.

## Senior-engineer tips

- **Write the check before the code.** If you can't say how you'll know it's done, you're not ready to delegate. That's a cause-1 problem: decide first.
- **Treat evidence as part of the deliverable.** A change without the command and its output is unfinished, just like a PR without tests.
- **Prefer a stronger rung on the ladder for repeated work.** A check you keep typing belongs in `/goal`, a hook or a skill.
- **Steer with facts, not frustration.** "The slow part is the projects query, not the avatar" helps; "that's wrong, try again" doesn't.
- **Re-read the Best practices page monthly.** It changes as Claude Code changes, and new tools (like `/verify` or `/goal`) often replace an old manual habit.

## Try it yourself

- [ ] Re-read the [Best practices](https://code.claude.com/docs/en/best-practices.md) sections "Tell Claude what it can't see", "Give Claude a check to run" and "Steer the session". *(done when: you've noted one thing you'll do differently)*
- [ ] Use the pre-task checklist on every task for one week. *(done when: five tasks done with it; note any change in corrections needed)*
- [ ] Rewrite three thin prompts from your history into specific ones with a pass/fail check. *(done when: three rewrites in `NOTES.md`)*
- [ ] Run one spec-review subagent with "skip style" on a real change. *(done when: you've acted on or dismissed each finding)*

## Check your understanding

1. What three things should a specific prompt say, according to the docs?
2. List the four rungs of the check ladder, weakest to strongest.
3. Why does "all tests pass" tell you very little, and what should you ask for instead?
4. Why does the review prompt end with "skip style"?
5. What should you do after two failed corrections, and why?

<details>
<summary>Answers</summary>

1. Name the file, describe the symptom, and say what "fixed" looks like.
2. In the prompt → as a goal (`/goal`) → as a `Stop` hook → by someone else (`/code-review` or a reviewer subagent).
3. It's a claim, not evidence: Claude may not have run the right tests, or misread the output. Ask for the command it ran and the output (or a screenshot).
4. A reviewer asked to find problems will always find something; without "skip style" you get style nits that lead to needless changes.
5. `/clear` and write one better prompt that includes what you learned. A third correction mostly adds more failed attempts to the context.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Name file + symptom + "fixed" | The shape of a specific prompt |
| `@path`, screenshot, `cat log \| claude -p` | Hand over evidence |
| "be ambitious: …" | Ask for the full version |
| "run X and keep going until it passes" | Check in the prompt |
| `/goal <condition>` | Check that keeps Claude working |
| `Stop` hook (exit code 2) | Check that runs every time Claude stops |
| `/code-review`, reviewer subagent + "skip style" | Independent check |
| `/verify` | Check the real app |
| `Esc`, `/rewind`, `/clear` | Steer, retry, restart |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Tell Claude what it can't see", "Give Claude a check to run", "Review against your spec", "Enforce the check with a Stop hook", "Steer the session", "What you can stop doing"
- [Commands](https://code.claude.com/docs/en/commands.md): `/verify`, `/goal`, `/code-review`

**Video companion (Udemy):** no dedicated lecture (the course has no lectures on this workflow).

---

[⬅ Common workflows](../01-common-workflows/README.md) · [⬆ Phase 4](../README.md) · [The feature loop ➡](../03-the-feature-loop/README.md)
