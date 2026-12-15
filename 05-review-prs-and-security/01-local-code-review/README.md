# 5.1 Local review with /code-review

> **Phase 5 · Code review, pull requests and security** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- `/code-review` (alias `/review`) reviews **your branch's commits ahead of upstream plus your uncommitted changes** for **correctness bugs**. It runs as a background subagent with its own context window, so it hasn't seen your conversation.
- Findings come in three severities:
  - **Important:** fix before merging, because the change adds it or makes it worse;
  - **Pre-existing:** already there; the change left it as it was;
  - **Nit:** minor, including breaks of a `CLAUDE.md` rule.
- Targets: a commit range (`HEAD~15..HEAD`), a branch comparison (`main...my-feature`), a PR number (`1234`) or a path (`src/auth`).
- Effort: `low` gives fewer, high-confidence findings; higher levels broaden coverage. Your last typed level is remembered.
- Flags:
  - `--fix` applies the findings;
  - `--comment` posts them on the PR;
  - `--max-findings` changes the cap;
  - `ultra` runs the cloud ultrareview ([5.3](../03-ultrareview/README.md)).
- Shape it with your `CLAUDE.md` and a `REVIEW.md`. For cleanup rather than bugs, use `/simplify`.

## What it is

**In plain English:** before you commit or open a PR, a second Claude reads your change with fresh eyes, the way a careful colleague would, and tells you what's broken. Because it runs in its own context, it hasn't absorbed your assumptions from the conversation.

From the official docs:

> "Claude reviews the changes on your branch, looks for correctness bugs, and reports what it found in your conversation."

It's the fourth rung of the check ladder from [4.2](../../04-everyday-engineering-workflow/02-best-practices-deep-dive/README.md), *"by someone else"*, and step 7 of the [feature loop](../../04-everyday-engineering-workflow/03-the-feature-loop/README.md).

## Why it matters

The person (or agent) who wrote the code is the worst-placed to review it. They share its blind spots. A review by a separate context catches what the author missed: the null case, the swapped arguments, the error path that leaks.

A senior engineer never merges code only its author has looked at. `/code-review` makes an independent first pass free and fast, so your own review can focus on design and intent instead of hunting for typos.

## How it works

### Running it

```text
/code-review
```

In a terminal session it runs as a **background subagent**, so you can keep working. *"The findings arrive in your conversation when the review completes."*

**What it reviews by default:** your branch's commits ahead of its upstream branch **plus your uncommitted changes**. Without an upstream, it compares against `main` (or the previous commit).

**Choosing a target** (from the docs):

| To review | Type |
| --- | --- |
| Your current branch and uncommitted changes | `/code-review` |
| Your last 15 commits | `/code-review HEAD~15..HEAD` |
| One branch against another | `/code-review main...my-feature` |
| A single commit | `/code-review abc1234^..abc1234` |
| A pull request by number | `/code-review 1234` |
| A file or directory | `/code-review src/auth` |

### Severities

| Severity | Meaning (from the docs) | Your action |
| --- | --- | --- |
| **Important** | "A bug that should be fixed before merging, because the reviewed change adds it or makes it worse" | Fix it now |
| **Pre-existing** | "A bug already in the codebase that the change leaves as it was" | Decide: fix now, or file an issue |
| **Nit** | "A minor issue worth fixing: code that breaks a `CLAUDE.md` rule, or a bug that harms nobody, such as a misleading log message" | Fix if cheap |

On Opus 5.5 and Fable models below `max` effort, pre-existing bugs and nits are **hidden by default**. Security problems and `REVIEW.md` violations still appear. Show the hidden ones with `--include-nits --include-pre-existing`.

### Effort and flags

**Effort:**
- `low`: *"reports the findings it's most confident in, so you see fewer false positives"*;
- `medium` through `max`: *"broadens coverage"*;
- `ultra`: runs the cloud ultrareview instead ([5.3](../03-ultrareview/README.md)).

If you don't type a level, it reuses the last one you typed, even from an earlier session (or else your session's effort).

| Flag | What it does |
| --- | --- |
| `--fix` | Also asks Claude to apply the findings to your working tree (through your permission mode) |
| `--comment` | Posts findings as inline comments on a GitHub PR (or a single note on a GitLab merge request) |
| `--max-findings <n>` / `all` / `default` | Report up to n findings, lift the limit, or reset it |
| `--include-nits`, `--include-pre-existing` | Show the findings hidden by default |

Order matters: effort level first, then flags, then the target. The target is *"the text after the effort level and flags."* Example: `/code-review high --fix main...feature/password-reset`.

> **Note on `--fix` in the background:** edits from a background review's `--fix` fall outside `/rewind` checkpoints, so use git to undo them if needed.

### Acting on findings

The docs' three-step flow is: run `/code-review`, keep working, then act on the findings. For example: *"Ask Claude to fix what the review found."* A good pattern:

```text
Fix the Important findings from the review. For each Pre-existing finding, tell me whether it's
worth fixing in this PR or should be an issue. Then run the tests and show me the output.
```

### Shaping the review

| To | Use |
| --- | --- |
| Give every review your project's rules | Your `CLAUDE.md`: *"the review follows your `CLAUDE.md`"*. Rule breaks show up as nits. |
| Give review-specific instructions | A `REVIEW.md` at the repo root (read from the origin default branch), or in a subdirectory |
| Replace the review entirely | Write your own skill named `code-review` |
| Measure what the review catches on your past bugs | `/eval-builder` |

### Related tools

| Tool | Focus |
| --- | --- |
| `/code-review` | Correctness bugs in your change |
| `/simplify` | *"reviews for cleanup only and applies its fixes"*; not a bug hunt |
| `/verify` | Runs your app to confirm a change works ([4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md)) |
| `/security-review` | A security pass on your branch's changes ([5.4](../04-security-scanning/README.md)) |
| `/code-review ultra` | Deep cloud review with verified findings ([5.3](../03-ultrareview/README.md)) |
| A reviewer subagent with your spec | *"review … against SPEC.md … skip style"* ([4.2](../../04-everyday-engineering-workflow/02-best-practices-deep-dive/README.md)) |

**Cost:** *"The review runs in your own session, so it counts toward your plan's usage or API billing the same way the rest of the session does."*

## Hands-on example

Use a branch from Phase 4 with real changes.

**1. Review the branch.**

```text
/code-review
```

Keep working, or wait. **What you should see:** findings grouped by severity, each with a file location and an explanation, or a note that nothing was found.

**2. Record your decisions** (the syllabus exercise). For every finding, write one line in your notes:

| Finding | Severity | Accepted? | Why |
| --- | --- | --- | --- |
| Missing null check in `profile.ts` | Important | Yes | Real crash on new users |
| Log message wording | Nit | No | Not worth the churn |

**3. Fix and re-check.**

```text
Fix the findings I accepted, run the tests and typecheck, and show me the output.
```

Then run `/code-review` again on the branch.

**4. Try a target and the hidden findings.**

```text
/code-review src/api --include-pre-existing
```

**5. Add a review rule.** If the review missed something your team cares about, add one line to `CLAUDE.md` (or create a `REVIEW.md`), e.g. *"Every new API route must check the user's role with `requireRole`."* Re-run and see it applied.

## Use cases

| Situation | Command |
| --- | --- |
| Before every commit on a feature branch | `/code-review` |
| Before opening a PR, with fixes applied | `/code-review --fix`, then read the diff |
| Reviewing a teammate's PR locally | `/code-review 1234` |
| Auditing one module | `/code-review src/billing --include-pre-existing` |
| Fast check, few false positives | `/code-review low` |
| Big or risky change before merge | `/code-review ultra` ([5.3](../03-ultrareview/README.md)) |

## Common mistakes

- **Accepting every finding automatically** → needless changes and churn. **Fix:** decide per finding and write down why.
- **Using `--fix` without reading the result** → the review's fixes become unreviewed code. **Fix:** read the diff after `--fix`, like any other change.
- **Expecting style feedback** → it looks for correctness bugs. **Fix:** use `/simplify` for cleanup; linters for style.
- **Treating "no findings" as proof** → a review can miss bugs. **Fix:** keep tests, verification and your own review.
- **Never tuning it** → the same false positives every time. **Fix:** add rules to `CLAUDE.md` or `REVIEW.md`; use `/eval-builder` to measure.

## Senior-engineer tips

- **Run it before you ask a human.** Human reviewers should spend their attention on design and intent, not on bugs an automated pass would catch.
- **Keep a decisions log.** Which findings you accept and reject tells you how to tune `REVIEW.md`, and shows reviewers your judgment.
- **Treat Pre-existing findings as a backlog, not noise.** File issues instead of silently ignoring them.
- **Use the spec review for "did we build the right thing".** `/code-review` finds bugs; a subagent reviewing against `SPEC.md` finds gaps.
- **Escalate by risk, not by habit.** Local review for every change; ultrareview for substantial or risky ones.

## Try it yourself

- [ ] Run `/code-review` on each Phase 4 PR and record which findings you accepted and why (the syllabus exercise). *(done when: a decisions table exists for each PR)*
- [ ] Run one review with a non-default target (a range, a PR number or a path). *(done when: you've seen a review of exactly that target)*
- [ ] Add one review rule to `CLAUDE.md` or `REVIEW.md` and see it enforced as a finding. *(done when: a re-run flags a violation)*

## Check your understanding

1. What does `/code-review` review by default?
2. What are the three severities, and what does each mean?
3. What do `low` and higher effort levels change?
4. What does `--fix` do, and what's the catch in a background review?
5. How is `/code-review` different from `/simplify`?

<details>
<summary>Answers</summary>

1. Your branch's commits ahead of its upstream branch plus your uncommitted changes (against `main` or the previous commit if there's no upstream).
2. Important (a bug the change adds or makes worse; fix before merge), Pre-existing (a bug already there that the change left as it was), Nit (minor, such as breaking a `CLAUDE.md` rule or a harmless bug).
3. `low` reports only the most confident findings, so fewer false positives; `medium` through `max` broaden coverage.
4. It asks Claude to apply the findings to your working tree; in a background review those edits fall outside `/rewind` checkpoints, so use git to undo them.
5. `/code-review` looks for correctness bugs; `/simplify` reviews for cleanup only and applies its fixes.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/code-review` (`/review`) | Review branch + uncommitted changes |
| `/code-review <range\|branch...branch\|PR#\|path>` | Review a specific target |
| `/code-review low` … `max` | Effort (remembered) |
| `--fix`, `--comment` | Apply findings; post to the PR |
| `--max-findings <n\|all\|default>` | Change the findings cap |
| `--include-nits --include-pre-existing` | Show hidden findings |
| `CLAUDE.md`, `REVIEW.md` | Rules the review follows |
| `/simplify` | Cleanup-only review that applies fixes |
| `/code-review ultra` | Cloud ultrareview |

## Sources

**Official docs:**

- [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local.md): running, targets, what the review reads and edits, severities, effort and flags, `REVIEW.md`, `/eval-builder`, related tools
- [Best practices](https://code.claude.com/docs/en/best-practices.md): review by someone else; review against your spec
- [Commands](https://code.claude.com/docs/en/commands.md): `/code-review`, `/simplify`, `/security-review`

**Video companion (Udemy):** no dedicated lecture. Production readiness (132–142) covers related ideas.

---

[⬅ Phase 5 overview](../README.md) · [⬆ Phase 5](../README.md) · [/ship and /steward ➡](../02-ship-and-steward/README.md)
