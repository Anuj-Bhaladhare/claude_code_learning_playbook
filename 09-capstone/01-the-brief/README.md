# 9.1 The capstone brief

> **Phase 9 · Capstone and portfolio** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~9 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The capstone proves you can take **a small but real SaaS product from idea to production** with Claude Code, using every phase of this playbook. You have about **two weeks** (weeks 11–12).
- **Pick something you'd use yourself**: a team standup tracker, an invoice generator, a job-application tracker. Real use gives you real requirements and a reason to care about quality.
- **Required pieces:** auth, a relational database with migrations, an API, a React or Next.js frontend, one external integration (MCP or API), unit + integration + at least one end-to-end test, CI on GitHub with lint, typecheck, tests and Claude review, and a deploy to a free tier with a rollback plan.
- **Keep the scope small:** 5–8 features in version 1 and a written "out of scope" list. A finished small product beats an unfinished big one.
- What makes it portfolio-ready isn't the product. It's **evidence of judgment**: clean PRs, tests that catch real bugs, enforced guardrails, and a clear account of where you overrode the agent.

## What it is

In plain words: so far you've practiced each skill on a practice project, one phase at a time. The capstone puts them together on one product, built the way a senior engineer works with Claude Code: you own the spec, the checks and the review; Claude writes most of the code.

The syllabus: *"The capstone proves you can take a product from idea to production with Claude Code, using every phase above."*

This step is the brief: choosing the product and writing down what it must include. You don't write code yet.

| Step | What you produce |
| --- | --- |
| **9.1 The brief** | A one-page brief: product, core loop, required pieces, scope |
| [9.2 Spec and architecture](../02-spec-and-architecture/README.md) | `SPEC.md` and an architecture decision record |
| [9.3 Project setup](../03-project-setup/README.md) | `CLAUDE.md`, rules, skills, hooks, a reviewer subagent |
| [9.4 Building with the loop](../04-building-with-the-loop/README.md) | 10–15 PRs through the feature loop |
| [9.5 CI, review and deploy](../05-ci-review-and-deploy/README.md) | CI, a security scan, a deploy, a scheduled task |
| [9.6 Portfolio write-up](../06-portfolio-writeup/README.md) | "How I used Claude Code" in your README |

## Why it matters

Two developers both build a task tracker with an AI agent in a weekend. One repository has a single 4,000-line commit, no tests and a README that says "built with AI". The other has 14 small PRs, each with tests and a review, a `CLAUDE.md`, hooks that block edits to migrations, a failing-test-first history on its two bug fixes, and a README that explains where the agent was overruled and why.

An interviewer can't tell how good the first developer is. The second repository answers the question they actually have: *can this person direct an agent and keep quality high?* The syllabus: *"Employers now assume you use AI. What stands out is evidence of judgment."*

The brief is where that starts. A product you'd use and a scope you can finish give you room to do every step properly.

## How it works

### 1. Pick the product

Good capstone products share four traits:

| Trait | Why |
| --- | --- |
| **You'd use it** | You'll know what "works" means without guessing, and you'll notice bugs |
| **One clear core loop** | e.g. "log today's update → see the team's updates → spot blockers". Everything else supports it |
| **Real data and users** | Auth and a relational database are natural, not bolted on |
| **One natural integration** | Email reminders, test-mode payments, web search: something that needs an external system |

Ideas from the syllabus: *"a team standup tracker, an invoice generator or a job-application tracker."* Others in the same size: a habit tracker for small teams, a reading list with shared notes, a simple booking page for one-person businesses.

Avoid: anything that needs a large dataset to be useful, real-money payments, or features you can't test end to end in two weeks.

### 2. Map the required pieces

| Required | What "done" looks like | Phase that taught it |
| --- | --- | --- |
| Auth | Sign up, sign in, sign out; protected routes | 4 (feature loop) |
| Relational database with migrations | Schema changes only through migrations, never by hand | 4, plus a hook in 6 |
| API | Validated inputs, consistent errors | 4, skill in 6 |
| React or Next.js frontend | The core loop works in the browser | 4 (`/verify`) |
| One external integration | Through MCP or an API, e.g. email, test-mode payments, web search | 6 (MCP) |
| Tests | Unit, integration, and at least one end-to-end test | 4 (test first) |
| CI on GitHub | Lint, typecheck, tests, plus Claude review on every PR | 5, 8 |
| Deploy to a free tier | A public URL, plus a written rollback plan | 9.5 |

### 3. Cut the scope

Write two lists: **in version 1** (5–8 features, all serving the core loop) and **explicitly out of scope**. The "out" list is as important as the "in" list: it's what you'll point Claude to when it suggests extras ([4.4](../../04-everyday-engineering-workflow/04-spec-and-plan-mode/README.md)).

A rough budget for two weeks at 8–10 hours a week:

| Days | Work | Step |
| --- | --- | --- |
| 1 | Brief, spec, ADR | 9.1, 9.2 |
| 2 | Repo, Claude setup, CI skeleton | 9.3, 9.5 |
| 3–10 | Features through the loop, 10–15 PRs | 9.4 |
| 11–12 | Security scan, deploy, scheduled task | 9.5 |
| 13–14 | Write-up and cleanup | 9.6 |

### How you must build it

From the syllabus, the rules for the capstone. You'll tick them off over the next five steps:

- `SPEC.md` written through the interview prompt, plus one architecture decision record in `docs/adr/`.
- A `CLAUDE.md` under 200 lines, scoped rules, two skills, three enforcing hooks and a read-only reviewer subagent, all committed.
- Every feature through the Phase 4 loop and shipped with `/ship`. Aim for 10–15 PRs.
- At least one feature built in a parallel worktree, and one scheduled task running.
- A security scan with high-severity findings fixed.
- A README section titled "How I used Claude Code": what you delegated, what you reviewed, what you enforced.

## Hands-on example

Fill in [examples/capstone-brief.md](examples/capstone-brief.md). You can do it with Claude as a thinking partner, but **you** decide.

**1. Brainstorm, then choose.** In a fresh session (no repository needed yet):

```text
I'm choosing a capstone project: a small SaaS product I'd use myself, buildable in
two weeks, with auth, a relational database, an API, a React frontend and one
external integration. Here are three ideas: <idea 1>, <idea 2>, <idea 3>.
For each, describe the core loop in 3 steps and the riskiest part. Don't pick for me.
```

**2. Write the brief.** Copy the template and fill it in. An example for a team standup tracker:

| Field | Example |
| --- | --- |
| One sentence | A small team uses it to post daily standup updates, instead of a noisy chat thread |
| Core loop | Post today's update → see the team's updates → flag and clear blockers |
| Integration | Email: a daily digest to each member (through an email API in test mode) |
| In v1 | Sign up and teams; post update; team feed; blockers; daily digest; basic settings |
| Out of scope | Mobile app, Slack integration, analytics, billing |

**3. Pressure-test it:**

```text
Read this brief. What would most likely stop me from finishing in two weeks?
Which in-scope feature would you cut first, and why? Don't edit the file.
```

Cut at least one thing if the answer convinces you.

**4. Commit it** as `docs/brief.md` in a new, empty repository.

## Use cases

| Product idea | Core loop | Natural integration |
| --- | --- | --- |
| Team standup tracker | Post update → team feed → blockers | Daily email digest |
| Invoice generator | Add client → create invoice → send PDF | Payments in test mode, or email |
| Job-application tracker | Add application → move through stages → follow up | Web search for company info |
| Habit tracker for small teams | Check in → streaks → team view | Email reminders |
| Booking page for one-person businesses | Set availability → client books → confirmation | Email confirmation |

## Common mistakes

- **A product you won't use.** → Requirements are guesses and quality feels optional. **Fix:** pick something from your own week.
- **Too many features.** → Two weeks in, nothing is finished or deployed. **Fix:** 5–8 features around one core loop; a written out-of-scope list.
- **Skipping the boring pieces** (migrations, CI, end-to-end test). → They're exactly what shows senior judgment. **Fix:** treat them as features with their own PRs.
- **A clone of a famous product.** → It invites comparison you can't win in two weeks. **Fix:** a small product with a specific user.
- **Letting Claude choose the product.** → You lose the "would I use this?" test. **Fix:** use Claude to stress-test options, then decide yourself.

## Senior-engineer tips

- **Scope is a senior skill.** Saying "not in v1" clearly, in writing, is part of what you're demonstrating.
- **Pick the riskiest piece and do it early.** If the integration is the unknown, put a thin version of it in the first few PRs.
- **Plan the evidence now.** Decide what your write-up (9.6) will show: a guardrail that caught a mistake, a bug found by a test, a PR where you overrode Claude. Then make sure the project produces it.
- **Optional next step:** after the capstone, the syllabus suggests Udemy lectures 132–143 on production readiness and the Claude Certified Architect exam.

## Try it yourself

- [ ] Choose a product using the four traits. *(done when: you can say its core loop in one sentence)*
- [ ] Fill in the brief template, including at least three out-of-scope items. *(done when: every required piece has a concrete choice)*
- [ ] Pressure-test the brief with Claude and cut at least one feature or explain why not. *(done when: `docs/brief.md` is committed in a new repository)*

## Check your understanding

1. Name the required pieces of the capstone.
2. Why should you pick a product you'd use yourself?
3. What does an "out of scope" list do for you later in the project?
4. According to the syllabus, what makes the capstone portfolio-ready?

<details>
<summary>Answers</summary>

1. Auth, a relational database with migrations, an API, a React or Next.js frontend, one external integration (MCP or API), unit + integration + at least one end-to-end test, CI on GitHub with lint, typecheck, tests and Claude review, and a deploy to a free tier with a rollback plan.
2. You know what "working" means without guessing, you notice bugs, and you have a real reason to keep quality high.
3. It's what you point to when Claude (or you) wants to add extras. It keeps the project finishable.
4. Evidence of judgment: a clean PR history, tests that catch real bugs, enforced guardrails, and a clear account of where you overrode the agent.

</details>

## Quick reference

| Item | Value |
| --- | --- |
| Time | Weeks 11–12 (about 8–10 hours a week) |
| Size | One core loop, 5–8 features in v1 |
| Required | Auth, relational DB + migrations, API, React/Next.js, one integration, unit/integration/E2E tests, CI with Claude review, free-tier deploy + rollback |
| Process | `SPEC.md` + ADR, full Claude setup, feature loop + `/ship` (10–15 PRs), one worktree feature, one scheduled task, security scan, write-up |
| Output of this step | `docs/brief.md` |

## Sources

**Primary syllabus:** "Capstone and portfolio" in `doc/Claude Code from scratch to senior level.md` (brief, required pieces, build rules, portfolio guidance). There's no single official docs page for this step; later steps link to the docs they use.

**Video companion (Udemy):** 112

---

[⬅ Phase 9 overview](../README.md) · [⬆ Phase 9](../README.md) · [Spec and architecture ➡](../02-spec-and-architecture/README.md)
