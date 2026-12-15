# 4.3 The feature loop

> **Phase 4 · The everyday engineering workflow** · Step 3 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The **feature loop** is the disciplined way to ship every non-trivial change with Claude Code. It has seven steps: **branch → spec → plan → test first → implement against the check → verify the real app → review and ship**.
- **One feature, one branch, one session.** Name the session after the branch.
- Each step closes a gap from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md):
  - the spec and plan supply **missing information**;
  - the failing test and `/verify` provide the **check**;
  - review catches what both missed.
- You own the spec, the checks and the review. Claude writes most of the code.
- Scale it to the task: a typo fix skips straight to the change, but anything you'd want reviewed gets the whole loop.

## What it is

**In plain English:** the feature loop is a routine, like a pilot's pre-flight checklist. You don't skip steps because the flight looks easy. It's what separates a senior engineer using an AI agent from someone "vibe coding" until something seems to work.

The loop comes from this playbook's syllabus. Each step is built on official Claude Code features and guidance:

```mermaid
flowchart LR
    B[1 Branch] --> S[2 Spec] --> P[3 Plan] --> T[4 Test first]
    T --> I[5 Implement<br/>against the check] --> V[6 Verify<br/>the real app] --> R[7 Review<br/>and ship]
    V -.->|bug found| T
    R -.->|review finding| I
```

| Step | What you do | Claude Code feature | Covered in |
| --- | --- | --- | --- |
| 1. Branch | One feature, one branch, one session | `git switch -c`, `claude -n <name>` | [1.5](../../01-install-interfaces-sessions/05-managing-sessions/README.md) |
| 2. Spec | Have Claude interview you; write `SPEC.md`; start fresh | The docs' interview prompt; `/clear` | [4.4](../04-spec-and-plan-mode/README.md) |
| 3. Plan | Review and push back on the plan before any code exists | Plan mode | [4.4](../04-spec-and-plan-mode/README.md) |
| 4. Test first | A failing test that reproduces the behaviour | Prompting + running tests | [4.5](../05-test-first-and-verification/README.md) |
| 5. Implement | Make it pass; run suite and typecheck; show output | The check ladder; `/goal` | [4.5](../05-test-first-and-verification/README.md), [4.6](../06-the-goal-command/README.md) |
| 6. Verify | Run and look at the real app | `/verify` | [4.5](../05-test-first-and-verification/README.md) |
| 7. Review and ship | Independent review, PR, you merge | `/code-review`, `/ship` | Phase 5 |

## Why it matters

Without the loop, a typical feature goes like this. A vague prompt leads to a plausible implementation. You notice a missing case and correct it. Claude patches it, which breaks something else. Another correction, and the context fills with failed attempts. Eventually it "works", nobody knows exactly what it does, and the review is painful.

With the loop:
- the **spec** settles the questions up front;
- the **plan** catches a wrong approach while it's still cheap to change;
- the **failing test** defines done;
- **implementation** runs against that test, so Claude can work on its own;
- **verification** catches what tests miss;
- **review** catches what everyone missed.

Each step costs minutes and saves hours. Over a week, you ship more, with fewer bugs, and you understand every change.

## How it works

### 1. Branch

```bash
git switch main && git pull
git switch -c feature/password-reset
claude -n feature/password-reset
```

One branch keeps the diff reviewable; one named session keeps the context focused ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)) and easy to resume. For several features at once, use worktrees (Phase 7).

### 2. Spec (for anything non-trivial)

From the Best practices page:

```text
Interview me until you could write the spec, then write it to SPEC.md.
```

Then *"start a fresh session to build from it, so the build begins with a clean context and a written definition of done."* Details and a template in [4.4](../04-spec-and-plan-mode/README.md).

### 3. Plan

Switch to plan mode (`Shift+Tab` until `⏸ plan mode on`, or `claude --permission-mode plan`) and ask for a plan based on `SPEC.md`. **Push back before any code exists:** wrong files, a missing case, an approach you don't want. A plan is the cheapest place to fix a mistake. ([4.4](../04-spec-and-plan-mode/README.md))

### 4. Test first

```text
Write a failing test that reproduces this, run it, show me it fails.
```

A test you've seen fail proves two things: the behaviour isn't there yet, and the test can detect it. ([4.5](../05-test-first-and-verification/README.md))

### 5. Implement against the check

```text
Make it pass; run the suite and typecheck; show me the output.
```

For longer runs, give Claude a goal it can check by itself:

```text
/goal all tests in tests/auth pass and lint is clean
```

([4.6](../06-the-goal-command/README.md))

### 6. Verify the real app

Run `/verify`, a bundled skill that confirms a change *"by building, running, and observing the app"*, or open the app yourself. Tests miss UI and integration bugs. ([4.5](../05-test-first-and-verification/README.md))

### 7. Review and ship

Read the diff yourself, then get an independent review that hasn't seen your conversation (`/code-review`), open the PR, and **merge it yourself**. Phase 5 covers this step.

### Scaling the loop

| Change | Steps to use |
| --- | --- |
| Typo, copy change, one-line config | Branch (or not) → change → check |
| Small bug with a clear cause | Branch → test first → implement → review |
| Feature or non-obvious bug | **All seven steps** |
| Risky change (auth, payments, data migration) | All seven, plus a stronger review (Phase 5) and Manual permission mode for the risky part |

### The roles

| You own | Claude does |
| --- | --- |
| What to build (spec) and how to judge it (checks) | Interviewing you, drafting the spec and plan |
| Approving the plan | Exploring the code, proposing the plan |
| Deciding what "done" means | Writing tests and code until the checks pass |
| Reviewing and merging | Running checks, showing evidence, opening the PR |

## Hands-on example

Ship one small feature on your practice project with the full loop. A printable version is in [examples/feature-loop-checklist.md](examples/feature-loop-checklist.md). This walkthrough uses "users can change their display name". Pick a real small feature of your own.

**1. Branch and session.**

```bash
git switch -c feature/display-name
claude -n feature/display-name
```

**2. Spec.**

```text
I want users to be able to change their display name from the profile page. Interview me
until you could write the spec, then write it to SPEC.md.
```

Answer the questions (length limits? uniqueness? who can see it?). Read `SPEC.md`. Then `/clear`.

**3. Plan.** `Shift+Tab` to plan mode:

```text
Read SPEC.md and plan the implementation. List the files you'll change, the tests you'll
add, and anything you're unsure about.
```

Push back on at least one point, then approve.

**4. Test first.**

```text
Write failing tests for the "done when" items in SPEC.md, run them, and show me they fail.
```

**5. Implement.**

```text
Make the tests pass. Then run the full test suite, the typecheck and lint, and show me the output.
```

**6. Verify.**

```text
/verify
```

Or run the app and try the feature yourself, including an empty name and a too-long name.

**7. Review.** Read `git diff main`, then ask for an independent review ([4.2](../02-best-practices-deep-dive/README.md)), commit, and open the PR. Phase 5 adds `/code-review` and `/ship`.

## Use cases

| Situation | How the loop helps |
| --- | --- |
| A feature request with fuzzy requirements | The spec interview finds the questions before any code |
| Claude keeps choosing the wrong approach | Plan mode catches it before implementation |
| "It works on my machine" bugs after merge | Test first + verify the real app |
| Reviews keep finding missing edge cases | The spec lists them; the tests cover them |
| You need to explain a change to your team | `SPEC.md`, the plan and the PR form a clear record |

## Common mistakes

- **Skipping the spec "because it's small"** → the questions come up during implementation instead, as corrections. **Fix:** if you can't list "done when" items, it's not small.
- **Building in the same session as the spec interview** → the context is full of discussion. **Fix:** `/clear` after `SPEC.md` is written.
- **Approving the first plan without reading it** → you lose the cheapest chance to correct course. **Fix:** push back on at least one thing every time.
- **Writing tests after the code** → tests that pass by construction and prove nothing. **Fix:** see them fail first.
- **Letting Claude merge** → nobody independent looked at the change. **Fix:** you merge, after review.

## Senior-engineer tips

- **The loop is about where your attention goes.** You spend attention on spec, plan and review, which are the high-leverage moments, and almost none on typing code.
- **Keep artefacts.** `SPEC.md`, plans and PR descriptions are documentation your future self (and future Claude sessions) can read.
- **Measure your loop.** Track corrections per feature in the checklist's notes. If a step keeps causing them, that's where to improve (a `CLAUDE.md` line, a skill, a hook).
- **Don't make the loop heavier than the task.** The point is judgment, not ceremony. Scale it as in the table above.
- **Make it the team standard.** A shared loop makes Claude-written PRs predictable to review: every PR has a spec, tests and evidence.

## Try it yourself

- [ ] Ship three features with the full loop, each as its own branch and PR (the syllabus exercise for this phase). *(done when: three merged PRs, each with `SPEC.md` or a spec in the PR)*
- [ ] Fill in the checklist's notes for each feature. *(done when: you can name which step needed the most corrections)*
- [ ] Turn one lesson from those notes into a permanent fix: a `CLAUDE.md` line, a rule or a skill idea. *(done when: the fix is committed or noted for Phase 6)*

## Check your understanding

1. List the seven steps of the feature loop.
2. Why start a fresh session after writing `SPEC.md`?
3. Which step is the cheapest place to fix a wrong approach, and why?
4. Why must you see the test fail before implementing?
5. Who merges the PR, and why?

<details>
<summary>Answers</summary>

1. Branch → spec → plan → test first → implement against the check → verify the real app → review and ship.
2. So the build starts with a clean context and a written definition of done, without the discussion from the interview filling the context.
3. Plan, because no code exists yet: changing a plan is one message, while changing an implementation means rewriting code.
4. It proves the behaviour isn't there yet and that the test can detect it. A test written after the code may pass for the wrong reason.
5. You do. The merge is the final human judgment; Claude writes and checks the code, and you own the review.

</details>

## Quick reference

| Step | Command or prompt |
| --- | --- |
| Branch | `git switch -c <branch>`; `claude -n <branch>` |
| Spec | "Interview me until you could write the spec, then write it to SPEC.md." → `/clear` |
| Plan | `Shift+Tab` to `⏸ plan mode on`, or `claude --permission-mode plan` |
| Test first | "Write a failing test that reproduces this, run it, show me it fails." |
| Implement | "Make it pass; run the suite and typecheck; show me the output." / `/goal <condition>` |
| Verify | `/verify` |
| Review | Read the diff; `/code-review`; you merge |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): brainstorm with Claude first (interview prompt, fresh session), give Claude a check to run, review against your spec, steer the session
- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): plan before editing, work with tests, create pull requests
- [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md): plan mode
- [Commands](https://code.claude.com/docs/en/commands.md): `/goal`, `/verify`, `/code-review`

**Video companion (Udemy):** no dedicated lectures. Lecture 81 (first project) and 75 (rewind) are related.

---

[⬅ Best practices, second read](../02-best-practices-deep-dive/README.md) · [⬆ Phase 4](../README.md) · [Specs and plan mode ➡](../04-spec-and-plan-mode/README.md)
