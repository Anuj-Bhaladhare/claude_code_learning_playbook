# 9.4 Building with the feature loop

> **Phase 9 · Capstone and portfolio** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~13 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Build **every feature** of the capstone through the seven-step **feature loop** from [4.3](../../04-everyday-engineering-workflow/03-the-feature-loop/README.md): branch → spec → plan → test first → implement against the check → verify the real app → review and ship.
- Ship each one with **`/ship`** ([5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)) and **merge it yourself**. Aim for **10–15 PRs**, each small enough to review in one sitting.
- Order the work: **foundations first** (schema, auth, the API skeleton, a first end-to-end test), then the **core loop**, then the **integration**, then polish.
- Build **at least one feature in a parallel worktree** (`claude --worktree <name>`, [7.3](../../07-parallel-agents/03-worktrees/README.md)) while another is in progress.
- Keep a **PR log**: what Claude did, what you checked, where you overrode it. It's the evidence for your write-up in 9.6.

## What it is

In plain words: this is the main build, days 3–10 of the capstone. Nothing new is introduced. Instead, you apply the Phase 4 workflow with discipline, ten to fifteen times, on a real product.

The loop, as you learned it in [4.3](../../04-everyday-engineering-workflow/03-the-feature-loop/README.md):

| Step | What you do | Tools |
| --- | --- | --- |
| 1. Branch | One feature, one branch, one session | `git switch -c`, `claude -n <name>` |
| 2. Spec | The feature's section of `SPEC.md`, or a short feature spec via the interview prompt | Interview prompt; fresh session |
| 3. Plan | Push back on the plan before code exists | Plan mode |
| 4. Test first | A failing test that describes the behavior | Run it; see it fail |
| 5. Implement | Make it pass; run the suite and typecheck; show the output | The `Stop` hook from 9.3, `/goal` for longer runs |
| 6. Verify | Run and look at the real app | `/verify` |
| 7. Review and ship | Independent review; PR; you merge | `spec-reviewer`, `/code-review`, `/ship` |

## Why it matters

The difference between a vibe-coded app and a professional one is rarely visible in the UI. It's in the history: whether each change had a test before it, whether someone other than the author checked it, whether the PR is small enough to understand.

Ten disciplined PRs also teach Claude your project as you go. Each time it gets something wrong twice, you add a line to `CLAUDE.md`, a rule or a skill (the trigger table from [6.1](../../06-extending-claude-code/01-choosing-an-extension/README.md)). By PR 10, sessions start with far less correction than PR 2.

## How it works

### Plan the PRs

A typical order for 10–15 PRs:

| # | PR | Why here |
| --- | --- | --- |
| 1 | Claude setup (9.3) | Everything after uses it |
| 2 | Project skeleton, CI skeleton (lint, typecheck, test) | Checks exist before features ([9.5](../05-ci-review-and-deploy/README.md)) |
| 3 | Database schema and first migration | Every feature depends on it |
| 4 | Auth: sign up, sign in, protected routes | Most features need a user |
| 5 | API skeleton with validation and error shape | Sets the pattern for all endpoints |
| 6 | First end-to-end test of sign-up → empty state | A real check through the whole stack |
| 7–10 | The core loop, one feature per PR | The product |
| 11 | The external integration | Isolated, behind an interface you can fake in tests |
| 12–13 | Settings, empty and error states, accessibility | "Be ambitious" polish ([4.7](../../04-everyday-engineering-workflow/07-prompting-habits/README.md)) |
| 14–15 | Fixes from the security scan and review | 9.5 |

Keep each PR to one feature. If the diff is too big to review in 20 minutes, split it.

### Backend features

Common workflows' recipes apply directly. For tests: *"When asking for tests, be specific about what behavior you want to verify."* A backend feature session might go:

```text
Read the "Blockers" section of SPEC.md and .claude/rules/api.md.
Write failing integration tests in tests/api/blockers.test.ts for: creating a
blocker, listing the team's open blockers, and a 403 for a user from another team.
Run them and show me they fail. Don't implement yet.
```

Then, after reviewing the tests:

```text
Make these tests pass. Use a migration for the schema change. Run the full suite
and typecheck, and show me the output.
```

### Frontend features

Frontend bugs hide from unit tests. Use `/verify` ([4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md)) and, for the core loop, an end-to-end test. Ask for the full version, not the smallest thing that works:

```text
Build the team feed page from SPEC.md. Be ambitious: loading, empty and error
states, keyboard navigation, and a mobile layout. Add an end-to-end test for
posting an update and seeing it in the feed.
```

### The integration

The required external integration (email, test-mode payments, web search) is part of the *product*: your app calls an API. Keep it behind a small module with a fake for tests, and keep keys in environment variables.

Separately, you can connect an **MCP server for Claude** during development ([6.4](../../06-extending-claude-code/04-mcp/README.md)), for example the email provider's MCP server or a database server for read-only queries. The Udemy capstone (lecture 117) does this. Mention it in your write-up if you use it.

### Review and ship each PR

1. **Spec check:** `@"spec-reviewer (agent)" check this feature against the Blockers section of SPEC.md` (the reviewer from 9.3).
2. **Correctness review:** `/code-review` ([5.1](../../05-review-prs-and-security/01-local-code-review/README.md)). Decide on each finding and write the decision in your PR log.
3. **Ship:** run `git status`, then `/ship`. It commits, opens the PR, reviews it and watches checks and comments. **You merge.**

### One feature in a parallel worktree

At least once, while one feature is in progress, start an independent one in a worktree ([7.3](../../07-parallel-agents/03-worktrees/README.md)):

```bash
claude --worktree settings-page
```

Choose features that don't touch the same files (for example, the settings page while the team feed is in progress). Merge one, rebase the other, re-run its tests, merge it. Record it in the PR log.

### Keep the PR log

Copy [examples/pr-log.md](examples/pr-log.md) to `docs/pr-log.md` in your capstone repo. One row per merged PR, plus a "Notable moments" list: a hook that blocked something, a test that caught a bug, a review finding you rejected. Fill it in **when you merge**; you won't remember details at the end.

## Hands-on example

One full feature, end to end, for the standup tracker: **blockers**.

**1. Branch and session:**

```bash
git switch -c feat/blockers
claude -n blockers
```

**2. Spec.** The feature has a section in `SPEC.md` already. Read it and tighten its acceptance criteria if needed.

**3. Plan** (plan mode):

```text
Read the Blockers section of SPEC.md. Plan the implementation: files to change,
the migration, the API routes, the UI, and the tests. Flag anything the spec
doesn't answer.
```

Push back on anything out of scope. Approve the plan.

**4. Test first.** Ask for failing tests (as in "Backend features" above). Read them: do they test the acceptance criteria, including the 403 case? Commit them if you like, so the history shows test-first.

**5. Implement.** *"Make these tests pass..."* When Claude tries to finish, the `Stop` hook runs the typecheck. If it fails, Claude keeps going.

**6. Verify:** `/verify` with the dev server running. Click through the feature yourself too.

**7. Review and ship:**

```text
@"spec-reviewer (agent)" check this branch's changes against the Blockers section of SPEC.md
```

```text
/code-review
```

Decide on each finding. Then `git status`, `/ship`, review the PR on GitHub, merge.

**8. Log it** in `pr-log.md`: test first yes, two review findings (one accepted, one rejected and why), one override ("Claude wanted a separate blockers table per team; I kept one table with a team ID, per ADR 0001").

Repeat for each feature.

## Use cases

| Situation | What to do |
| --- | --- |
| Claude repeats the same mistake twice | Add a line to `CLAUDE.md` or a rule, in its own small PR |
| A feature is bigger than expected | Split it into two PRs; update `SPEC.md` |
| A longer implementation run | `/goal all tests in tests/api pass and typecheck is clean` ([4.6](../../04-everyday-engineering-workflow/06-the-goal-command/README.md)) |
| A large mechanical change (rename, migration of calls) | `/batch` ([7.6](../../07-parallel-agents/06-workflows-and-batch/README.md)) |
| A bug found while building | Fix it test-first in its own PR |
| Two independent features at once | Two worktrees |

## Common mistakes

- **Skipping the test-first step "just this once".** → The history no longer shows the discipline, and the bug that test would have caught arrives later. **Fix:** every feature, every time.
- **Giant PRs.** → Nobody (including you) can review them properly. **Fix:** one feature per PR; split anything over 20 minutes to review.
- **Merging because CI is green.** → CI checks what it checks. **Fix:** read the diff, `/verify` the app, then merge.
- **Accepting every review finding.** → Needless churn and abstraction. **Fix:** decide per finding; reject with a reason and log it.
- **Two worktrees on overlapping files.** → Merge conflicts that cost more than the parallelism saved. **Fix:** pick truly independent features.
- **Not logging as you go.** → The write-up (9.6) becomes vague. **Fix:** update the PR log at every merge.

## Senior-engineer tips

- **Foundations first.** Auth, schema and the API pattern decide the shape of every later PR. Review those PRs hardest.
- **Use your setup, then improve it.** Each friction point is a chance to add a rule, a skill or a hook. That's the "grow from evidence" story your write-up needs.
- **Override on purpose, and write it down.** When you overrule Claude's approach, note what it proposed and why you chose differently. Those notes are the most valuable part of your portfolio.
- **Keep sessions short.** One feature per session, `/clear` between unrelated tasks ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)). It's faster and keeps your Pro limit healthy.

## Try it yourself

- [ ] Plan your 10–15 PRs in order, using the table as a guide. *(done when: the list is in your PR log)*
- [ ] Ship every feature through the seven-step loop with `/ship`, merging each yourself. *(done when: 10–15 PRs are merged and logged, the third part of the syllabus checklist)*
- [ ] Build one feature in a parallel worktree while another is in progress. *(done when: both are merged, and the worktree is removed)*
- [ ] Add at least one `CLAUDE.md` line, rule or skill because Claude got something wrong twice. *(done when: it's in its own PR and noted in "Notable moments")*

## Check your understanding

1. Name the seven steps of the feature loop.
2. Why do schema, auth and the API skeleton come before the core features?
3. What's the difference between the product's external integration and an MCP server for Claude?
4. What should you record in the PR log at each merge?
5. How do you pick the feature to build in a parallel worktree?

<details>
<summary>Answers</summary>

1. Branch, spec, plan, test first, implement against the check, verify the real app, review and ship.
2. Every later feature depends on them, and they set the patterns Claude will copy. Getting them right first prevents rework.
3. The product integration is your app calling an external API (email, payments) in production. An MCP server gives Claude tools during development; it's not part of the shipped app.
4. The feature, whether it was test-first, which review findings you accepted or rejected, where you overrode Claude, and whether it used a worktree.
5. One that doesn't touch the same files as the feature already in progress.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `git switch -c feat/<name>`, `claude -n <name>` | Branch and named session per feature |
| Plan mode | Review the plan before code |
| "Write failing tests ... show me they fail" | Test first |
| `/goal <condition>` | Longer implementation runs |
| `/verify` | Check the real app |
| `@"spec-reviewer (agent)"`, `/code-review` | Independent reviews |
| `/ship` | Commit, PR, review, watch; you merge |
| `claude --worktree <name>` | Parallel feature |
| [examples/pr-log.md](examples/pr-log.md) | Evidence for 9.6 |

## Sources

**Official docs:**

- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): "Work with tests", "Create pull requests", "Plan before editing", "Run parallel sessions with worktrees"
- Earlier lessons for each tool: the feature loop (4.3), `/verify` (4.5), `/goal` (4.6), `/code-review` (5.1), `/ship` (5.2), worktrees (7.3)

**Primary syllabus:** the capstone checklist items for the feature loop, 10–15 PRs, and one worktree feature.

**Video companion (Udemy):** 114, 115

---

[⬅ Project setup for Claude](../03-project-setup/README.md) · [⬆ Phase 9](../README.md) · [CI, review and deploy ➡](../05-ci-review-and-deploy/README.md)
