# Phase 9 — Capstone and portfolio

> **Status:** ✅ Written · **Time:** Weeks 11–12 · **Video companion (Udemy):** 112–118, then 132–143

## Goal

Take a small but real SaaS product from idea to production with Claude Code, using every phase. By the end of week 12 you have a live app, 10–15 reviewed PRs, enforced guardrails, and a README section that shows how you directed the agent.

## Why this phase matters

Every earlier phase taught one skill on a practice project. The capstone proves you can combine them under real constraints: a deadline, a product you care about, and a public result. It's also your portfolio piece.

The syllabus puts the point plainly: *"Employers now assume you use AI. What stands out is evidence of judgment: a clean PR history, tests that catch real bugs, enforced guardrails, and a clear account of where you overrode the agent."* This phase is designed to produce that evidence.

## Before you start

- Finish Phases 0–8. The capstone uses something from every one of them.
- A GitHub account, `gh` signed in, and a free-tier hosting account (Vercel, Render, Fly.io or similar).
- Your reusable pieces from earlier phases: the skills (6.2), hooks (6.3), reviewer subagent (7.2), and optionally your plugin (6.6).
- About 8–10 hours a week for two weeks. Watch your Pro usage with `/usage` (Phase 10).

## Big picture

```mermaid
flowchart LR
    B["9.1 Brief<br/>product + scope"] --> S["9.2 Spec + ADR"]
    S --> P["9.3 Claude setup<br/>CLAUDE.md, rules, skills,<br/>hooks, reviewer"]
    P --> L["9.4 Feature loop<br/>10–15 PRs"]
    P --> CI["9.5 CI + Claude review"]
    CI --> L
    L --> D["9.5 Security scan,<br/>deploy, scheduled task"]
    D --> W["9.6 Write-up<br/>How I used Claude Code"]
```

Steps 9.1–9.3 happen before any feature code. CI (9.5) starts early and runs on every feature PR. Security, deploy and the scheduled task come once the core loop works. The write-up comes last, built from the evidence you collected along the way.

## Key ideas

- **Small and finished beats big and unfinished.** One core loop, 5–8 features, a written out-of-scope list.
- **Write it down before building.** `SPEC.md` through the interview prompt; one ADR for the biggest decision.
- **Set up once, enforce always.** A short `CLAUDE.md`, scoped rules and skills for knowledge; hooks, deny rules and branch protection for guarantees.
- **Every feature through the loop.** Test first, verify the real app, independent review, `/ship`, and you merge.
- **Collect evidence as you go.** The PR log turns your work into a write-up that shows judgment.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [The capstone brief](01-the-brief/README.md) | ✅ Written |
| 2 | [Spec and architecture](02-spec-and-architecture/README.md) | ✅ Written |
| 3 | [Project setup for Claude](03-project-setup/README.md) | ✅ Written |
| 4 | [Building with the feature loop](04-building-with-the-loop/README.md) | ✅ Written |
| 5 | [CI, review and deploy](05-ci-review-and-deploy/README.md) | ✅ Written |
| 6 | [Portfolio write-up](06-portfolio-writeup/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] `SPEC.md` written through the interview prompt, plus one architecture decision record in `docs/adr/`.
- [ ] A `CLAUDE.md` under 200 lines, scoped rules, two skills, three enforcing hooks and a read-only reviewer subagent, all committed.
- [ ] Every feature through the Phase 4 loop and shipped with `/ship`. Aim for 10–15 PRs.
- [ ] At least one feature built in a parallel worktree, and one scheduled task running.
- [ ] A security scan with high-severity findings fixed.
- [ ] A README section titled "How I used Claude Code".

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `docs/brief.md` | Product, core loop, required pieces, scope | 9.1 |
| "Interview me until you could write the spec, then write it to SPEC.md." | The spec | 9.2 |
| `docs/adr/0001-<title>.md` | One architecture decision | 9.2 |
| `/init`, then cut `CLAUDE.md` to essentials | Project memory | 9.3 |
| `.claude/rules/`, `.claude/skills/`, `.claude/settings.json` hooks, `.claude/agents/` | The full Claude setup | 9.3 |
| Branch → spec → plan → test → implement → `/verify` → review + `/ship` | The feature loop | 9.4 |
| `claude --worktree <name>` | One parallel feature | 9.4 |
| `docs/pr-log.md` | Evidence for the write-up | 9.4 |
| CI + `claude-review.yml`, required checks | Every PR checked | 9.5 |
| `/security-review`, `/claude-security` | Security scan | 9.5 |
| `docs/deploy.md` | Rollback plan and drill | 9.5 |
| "How I used Claude Code" | Delegated, reviewed, enforced, overrode | 9.6 |

---

[⬅ Phase 8](../08-automation/README.md) · [⬆ Playbook home](../README.md) · [Start: The capstone brief ➡](01-the-brief/README.md)
