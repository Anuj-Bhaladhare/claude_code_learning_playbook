# 9.6 Portfolio write-up

> **Phase 9 · Capstone and portfolio** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~9 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Add a README section titled **"How I used Claude Code"** with three parts the syllabus requires: **what you delegated**, **what you reviewed** and **what you enforced**.
- Back every claim with **evidence**: links to PRs, the hook that blocked something, a review finding you rejected, a test that caught a bug. Your PR log from 9.4 is the source.
- Include **where you overrode the agent**, and why. The syllabus: *"What stands out is evidence of judgment: a clean PR history, tests that catch real bugs, enforced guardrails, and a clear account of where you overrode the agent."*
- Make the repository itself **readable to a stranger in five minutes**: a clear README, the live URL, `SPEC.md`, `docs/adr/`, a short `CLAUDE.md`, and a PR history of small, reviewed changes.
- Be **honest**, including one thing you'd do differently. Overclaiming ("Claude built it all perfectly") reads as a lack of judgment.

## What it is

In plain words: the write-up is the short explanation that turns your repository into evidence. Someone reviewing your portfolio won't read 15 PRs. They'll read your README for two minutes, click two or three links, and decide whether you direct an AI agent well.

The syllabus requirement: *"A README section titled 'How I used Claude Code': what you delegated, what you reviewed, what you enforced."*

| Part | Answers the question |
| --- | --- |
| **Delegated** | What did you trust Claude to do, and with what instructions? |
| **Reviewed** | How did you check its work, and what did you catch? |
| **Enforced** | Which rules were guaranteed, not just requested, and how? |
| **Overrode** | Where did your judgment differ from the agent's, and why? |

## Why it matters

From the syllabus: *"Employers now assume you use AI. What stands out is evidence of judgment."*

Compare two write-ups of the same product:

> "Built with Claude Code. AI-assisted development made this 10x faster."

> "Claude wrote most of the code from `SPEC.md`, test-first, across 14 PRs. I reviewed every PR; CI and a Claude review ran on each, and I rejected 6 of 31 review findings (see PR #8 for one). A `PreToolUse` hook blocked two attempts to edit migrations by hand. In PR #6 I overrode Claude's proposal for per-team tables, keeping one table with a team ID, per ADR 0001."

The first tells a reviewer nothing. The second shows you can specify, verify and enforce: exactly the senior-engineer skills this playbook has built.

## How it works

### Gather the evidence

You've been collecting it all along:

| Source | Gives you |
| --- | --- |
| PR log ([9.4](../04-building-with-the-loop/README.md)) | Counts, test-first history, accepted and rejected findings, overrides |
| "Notable moments" in the PR log | Hooks that blocked something, tests that caught bugs |
| `.claude/` and `CLAUDE.md` ([9.3](../03-project-setup/README.md)) | The setup: rules, skills, hooks, reviewer |
| `SPEC.md`, `docs/adr/` ([9.2](../02-spec-and-architecture/README.md)) | Specification and decisions, including "How Claude helped" |
| `docs/deploy.md` ([9.5](../05-ci-review-and-deploy/README.md)) | Rollback plan and drill |
| Security PRs (9.5) | Findings fixed with regression tests |
| `/usage` ([3.4](../../03-context-models-and-cost/04-managing-costs/README.md)) | Optional: how you kept usage under control |

### Write it

Start from [examples/how-i-used-claude-code.md](examples/how-i-used-claude-code.md). It has sections for delegated, reviewed, enforced, overrides, lessons and setup. Rules for good content:

- **Every claim links to evidence.** "I rejected review findings" → link one PR where you did.
- **Numbers where they're honest.** PR count, findings accepted/rejected, lines in `CLAUDE.md`.
- **Name the mechanism.** Not "I made sure it didn't touch secrets" but "a deny rule and a `PreToolUse` hook in `.claude/settings.json`".
- **One page.** Long write-ups don't get read.

You can ask Claude to draft it from your PR log, then rewrite it in your own words:

```text
Read docs/pr-log.md, CLAUDE.md, .claude/settings.json and docs/adr/.
Draft a "How I used Claude Code" README section using the structure in
<path>/how-i-used-claude-code.md. Use only facts from these files, link the PRs
by number, and mark anything you're unsure of with [CHECK]. Don't invent results.
```

Check every `[CHECK]` and every number against the actual PRs. The write-up is your claim, so it must be right.

### What makes the repository portfolio-ready

| Area | Ready when |
| --- | --- |
| README | What the product is, the live URL, screenshots, how to run it locally, then "How I used Claude Code" |
| PR history | 10–15 small PRs, each with a clear description, CI green, reviewed |
| Tests | Unit, integration and an end-to-end test; at least one test that caught a real bug |
| Guardrails | Hooks, deny rules and branch protection, committed and described |
| Docs | `SPEC.md`, `docs/adr/`, `docs/deploy.md` |
| Claude setup | A short `CLAUDE.md`, rules, skills and the reviewer, all committed |
| Clean up | No secrets, no dead code, no stray `TODO`s, `.claude/settings.local.json` not committed |

## Hands-on example

**1. Finish the PR log.** Make sure every merged PR has a row, and "Notable moments" has at least: one guardrail that held, one test that caught a bug, one rejected finding, one override.

**2. Draft** with the prompt above, then rewrite in your own words. Remove anything you can't link to.

**3. Polish the README** top section: one-sentence product description, live URL, two screenshots, "Run locally" steps (test them in a fresh clone).

**4. Get an outside read.** In a fresh session, use the read-only reviewer idea as a stranger's eye:

```text
You are a hiring manager with five minutes. Read README.md and follow at most three
links. What does this tell you about how the author works with AI coding tools?
What's unconvincing or unclear? Don't edit anything.
```

Fix what it finds unclear, but keep your own voice and judgment.

**5. Ship the write-up** as the final PR, through the same loop: review, CI, merge.

## Use cases

| Audience | Emphasize |
| --- | --- |
| A job application for a full-stack role | The PR history, tests and the "enforced" table |
| A senior or lead role | ADRs, overrides and the guardrail design |
| A team considering Claude Code | The setup (`CLAUDE.md`, hooks, reviewer) and usage habits |
| Your own future self | "What I'd do differently" |

## Common mistakes

- **Claims without links.** → Unverifiable, so they're ignored. **Fix:** a PR or file link for each claim.
- **"AI built it all".** → Suggests you didn't review. **Fix:** show delegation *and* review *and* enforcement.
- **Hiding the overrides.** → Overrides are the strongest evidence of judgment. **Fix:** list at least two, with reasons.
- **Letting Claude write it unchecked.** → Invented numbers or PRs that don't exist. **Fix:** draft with `[CHECK]` markers, verify everything.
- **A wall of text.** → Nobody reads it. **Fix:** one page, a table for the enforced rules.
- **Broken "run locally" steps.** → The first thing a reviewer tries fails. **Fix:** test them in a fresh clone.

## Senior-engineer tips

- **Judgment is the product.** The app shows you can ship; the write-up shows *how* you decided things. Lead with decisions, not features.
- **Show the guardrail that fired.** One transcript line where a hook blocked an edit to `prisma/migrations/` is worth a paragraph of claims.
- **Be specific about limits.** "The end-to-end test covers only the happy path of the core loop" shows you know what's tested and what isn't.
- **Keep it current.** If you keep developing the project, update the numbers and evidence.

## Try it yourself

- [ ] Complete the PR log with at least four notable moments. *(done when: each of guardrail, test, rejected finding and override has one entry)*
- [ ] Write the "How I used Claude Code" section, with every claim linked. *(done when: it's merged, the last item of the syllabus checklist)*
- [ ] Test "run locally" in a fresh clone, and get one outside read (a person or the prompt above). *(done when: everything they found unclear is fixed)*

## Check your understanding

1. What three parts must the "How I used Claude Code" section have?
2. Why include where you overrode Claude?
3. Where does the evidence for the write-up come from?
4. What's the safe way to use Claude to draft the write-up?

<details>
<summary>Answers</summary>

1. What you delegated, what you reviewed and what you enforced.
2. Overrides show your judgment: that you understood the trade-offs and didn't just accept the agent's output.
3. The PR log and its notable moments, the committed Claude setup, `SPEC.md` and ADRs, `docs/deploy.md`, and the security fix PRs.
4. Ask it to use only facts from your files, link PRs by number and mark uncertain points with `[CHECK]`; then verify every claim and rewrite it in your own words.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| [examples/how-i-used-claude-code.md](examples/how-i-used-claude-code.md) | Write-up template |
| Delegated / Reviewed / Enforced / Overrode | The four parts |
| PR log + notable moments | Evidence |
| Fresh-clone test | "Run locally" works |
| Final PR | Ship the write-up through the loop |

## Sources

**Primary syllabus:** "Capstone and portfolio" in `doc/Claude Code from scratch to senior level.md`: the "How I used Claude Code" requirement and "What makes it portfolio-ready". There's no single official docs page for this step.

**Video companion (Udemy):** 118

---

[⬅ CI, review and deploy](../05-ci-review-and-deploy/README.md) · [⬆ Phase 9](../README.md) · [Phase 10: Habits and reference ➡](../../10-habits-and-reference/README.md)
