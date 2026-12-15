# 10.2 Daily habits

> **Phase 10 · Habits and reference** · Step 2 of 3
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~9 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Five habits for **every task**: one task, one branch, one session; a check exists before implementation; ask for evidence; review the diff before it's committed; anything corrected twice goes into `CLAUDE.md`, a skill or a hook.
- **Turn corrections into configuration.** Wrong convention twice → `CLAUDE.md`. Same procedure pasted again → a skill. A rule that must never break → a hook or deny rule. A repeated review comment → `CLAUDE.md` or `REVIEW.md`.
- **Keep up with changes weekly.** Claude Code ships changes almost every week. Every Monday, spend 10 minutes on the **changelog** (`/changelog` in a session) and the **What's new** digest.
- Check your version with `claude --version`. Commands get renamed (for example, `/release-notes` became `/changelog`, and the old name still works), so re-check the docs when a command behaves unexpectedly.
- These habits are the whole playbook in miniature. They're what keeps a senior workflow senior after the course ends.

## What it is

In plain words: twelve weeks of lessons collapse into a short routine you repeat every day. If you keep only one page from this playbook, keep [examples/daily-checklist.md](examples/daily-checklist.md).

The habits come from the syllabus's daily checklist, and each one maps back to a phase:

| Habit | Why | From |
| --- | --- | --- |
| One task, one branch, one session | Small context, clean history, cheap turns | [1.5](../../01-install-interfaces-sessions/05-managing-sessions/README.md), [3.1](../../03-context-models-and-cost/01-the-context-window/README.md) |
| A check exists before implementation starts | Claude can work until the check passes, and you can trust "done" | [4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md) |
| Evidence requested: commands and their output | "All tests pass" is a claim; output is evidence | [4.2](../../04-everyday-engineering-workflow/02-best-practices-deep-dive/README.md) |
| You review the diff before it's committed | You own what ships | [5.1](../../05-review-prs-and-security/01-local-code-review/README.md) |
| Corrected twice → `CLAUDE.md`, a skill or a hook | The same mistake shouldn't cost you a third time | [6.1](../../06-extending-claude-code/01-choosing-an-extension/README.md) |
| Weekly: changelog and What's new | Features and defaults change often | This step |

## Why it matters

Skills fade without routine. A developer who finished a course like this can slip back within a month: one long session for the whole day, "fix it" prompts without a check, merging because "Claude said tests pass". Quality drops slowly, and nothing tells you.

A short checklist catches the drift. And because Claude Code changes almost weekly, the Monday habit keeps your knowledge current: a feature you learned may have a new default, a renamed command, or a better replacement.

## How it works

### The five task habits

1. **One task, one branch, one session.** `git switch -c feat/<name>`, `claude -n <name>`. When the task is done, `/clear` or exit.
2. **A check before implementation.** A failing test, a typecheck, or a clear `/verify` target. Best practices: *"Give Claude something it can run that comes back pass or fail."*
3. **Ask for evidence.** End prompts with "run the tests and typecheck, and show me the output".
4. **Review the diff before it's committed.** `git diff`, and `/code-review` for anything non-trivial. Checkpoints don't replace git ([1.6](../../01-install-interfaces-sessions/06-checkpointing-and-rewind/README.md)).
5. **Corrected twice → make it permanent.** See below.

### Turning corrections into configuration

The docs: *"A repeated mistake or a recurring review comment is a CLAUDE.md edit, not a one-off correction in chat."* Choose the place by what kind of correction it is ([6.1](../../06-extending-claude-code/01-choosing-an-extension/README.md)):

| You corrected | Put it in | Example |
| --- | --- | --- |
| A convention or command, twice | `CLAUDE.md` | "Use `pnpm`, not `npm`" |
| Something specific to one folder | `.claude/rules/*.md` with `paths:` | "API handlers validate with `src/lib/schemas/`" |
| A multi-step procedure you keep pasting | A skill | `/new-migration` |
| A rule that must never break | A hook or deny rule | Block edits to `prisma/migrations/` |
| The same review comment | `CLAUDE.md` or `REVIEW.md` | "Every query filters by team ID" |
| Output style (too long, too short) | An output style | Concise ([3.5](../../03-context-models-and-cost/05-output-styles/README.md)) |

Make the change in its own small PR, so the team sees and reviews it. Once a month, run `/doctor prompt-audit` to find instructions that are stale or contradict each other.

### Keeping up with weekly changes

| Source | What it is | How to use it |
| --- | --- | --- |
| **Changelog** | Every release: additions, changes and fixes, generated from Claude Code's `CHANGELOG.md` | `/changelog` in a session shows what's new since your last update and can be searched; or read the changelog page |
| **What's new** | *"A weekly digest of notable Claude Code features, with code snippets, demos, and context on why they matter"* | Read the latest entry; try one feature |
| `claude --version` | Your installed version | Compare with the version a docs page requires ("requires v2.1.xxx or later") |

A practical note: at the time of writing, the What's new digest's newest entry was older than the newest changelog release. The changelog is the most up-to-date source; the digest explains the most important features in more depth.

Many docs pages state minimum versions. When a feature from this playbook doesn't work, check your version first.

## Hands-on example

**1. Pin the checklist.** Copy [examples/daily-checklist.md](examples/daily-checklist.md) somewhere you'll see it every day.

**2. Run one week with it.** At the end of each task, tick the five task habits honestly. Note which one you skipped most.

**3. Make one correction permanent.** When Claude gets something wrong for the second time this week, stop and ask:

```text
You've now made this mistake twice: <mistake>. Propose the smallest permanent fix:
a CLAUDE.md line, a scoped rule, a skill or a hook. Say which and why, then show
me the change. Don't apply it yet.
```

Review the proposal, apply it in its own PR.

**4. Monday, 10 minutes:**

```bash
claude --version
```

Then in a session:

```text
/changelog
```

Skim what changed since your last update. Open the What's new page and read the latest entry. Write down **one** thing to try this week.

**5. Re-check one lesson.** Pick one command or feature from this week's changes that this playbook covers, and check the lesson's docs link for any difference. Docs win over the playbook.

## Use cases

| Situation | Habit |
| --- | --- |
| Starting any task | Branch, named session, a check first |
| Claude says "done" | Ask for the commands and output |
| About to commit | `git diff`, `/code-review` if non-trivial |
| Claude repeats a mistake | `CLAUDE.md`, rule, skill or hook, in its own PR |
| Monday morning | `/changelog`, What's new, one thing to try |
| A playbook command doesn't behave as described | `claude --version`, then the docs page |

## Common mistakes

- **Correcting the same thing in chat every day.** → It never sticks; each session starts fresh. **Fix:** make it permanent after the second time.
- **Putting every correction in `CLAUDE.md`.** → It grows past 200 lines and adherence drops. **Fix:** rules, skills and hooks for what doesn't belong there.
- **Skipping the check "for a small change".** → Small changes break things too. **Fix:** at minimum, run the typecheck and tests.
- **Never reading the changelog.** → You miss new defaults, renamed commands and better tools. **Fix:** 10 minutes every Monday.
- **Trusting old tutorials or videos over the docs.** → Commands and defaults change. **Fix:** the docs are the source of truth; check the date.

## Senior-engineer tips

- **The checklist is boring on purpose.** Senior work is mostly consistent basics, not clever tricks.
- **Your setup is a product.** `CLAUDE.md`, rules, skills and hooks get small, reviewed improvements every week, just like code.
- **Retire things too.** When a new feature replaces a skill or hook you wrote, delete yours. Less configuration is easier to trust.
- **Teach it.** Explaining these habits to a teammate is the fastest way to notice which ones you've let slip.

## Try it yourself

- [ ] Use the daily checklist for one week. *(done when: you know which habit you skip most, and why)*
- [ ] Make at least one correction permanent with the smallest fitting fix. *(done when: it's merged in its own PR)*
- [ ] Do the Monday routine: `claude --version`, `/changelog`, What's new. *(done when: you've written down one thing to try this week, the Phase 10 checklist item)*

## Check your understanding

1. Name the five task habits.
2. Claude used `npm` instead of `pnpm` for the second time. Where does the fix go?
3. You keep pasting the same 8-step release procedure. Where does it go?
4. Where do you find what changed in Claude Code since your last update?
5. A command from this playbook doesn't exist in your session. What do you check first?

<details>
<summary>Answers</summary>

1. One task, one branch, one session; a check exists before implementation starts; evidence requested; you review the diff before it's committed; anything corrected twice goes into `CLAUDE.md`, a skill or a hook.
2. `CLAUDE.md`.
3. A skill (user-only, with `disable-model-invocation: true`, if it has side effects).
4. `/changelog` in a session (or the changelog page); the What's new digest for the highlights.
5. Your version (`claude --version`) against the docs page's version requirement, and whether the command was renamed (the changelog says).

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| [examples/daily-checklist.md](examples/daily-checklist.md) | The routine on one page |
| `claude -n <name>`, `/clear` | One task, one session |
| "show me the command and its output" | Evidence |
| `git diff`, `/code-review` | Review before committing |
| `CLAUDE.md`, `.claude/rules/`, skills, hooks | Make corrections permanent |
| `/doctor prompt-audit` | Find stale or conflicting instructions |
| `claude --version`, `/changelog` | What you have and what changed |
| code.claude.com/docs/en/whats-new | Weekly digest |

## Sources

**Official docs:**

- [What's new](https://code.claude.com/docs/en/whats-new/index.md): the weekly digest
- [Changelog](https://code.claude.com/docs/en/changelog.md): release history, `claude --version`, the `/release-notes` → `/changelog` rename
- [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): "build your setup over time", turning repeated corrections into `CLAUDE.md` edits
- [Best practices](https://code.claude.com/docs/en/best-practices.md): give Claude a check to run; ask for evidence

**Primary syllabus:** the "Daily habit checklist" in "Making the Pro plan last".

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Making your plan last](../01-making-your-plan-last/README.md) · [⬆ Phase 10](../README.md) · [Reference pages ➡](../03-reference-pages/README.md)
