# Phase 10 — Habits and reference

> **Status:** ✅ Written · **Time:** Ongoing · **Video companion (Udemy):** —

## Goal

Make your plan last, build daily habits, and know where to look things up. This phase has no new features to learn. It's the routine that keeps everything from Phases 0–9 working after the course ends.

## Why this phase matters

Skills fade without habits, and Claude Code changes almost every week. A senior workflow is a short, boring routine repeated daily: small sessions, a check before code, evidence, review, and turning corrections into configuration. Plus the knowledge of where to look when something is new or broken.

Read this phase at the end, and come back to it whenever your usage climbs or quality slips.

## Before you start

- Ideally, finish the capstone ([Phase 9](../09-capstone/README.md)). The habits make most sense once you've used every feature.
- Signed in with your plan, so `/usage` shows plan bars and recommendations.

## Big picture

```mermaid
flowchart LR
    U["10.1 Make the plan last<br/>/usage daily"] --> H["10.2 Daily habits<br/>5 task habits + Monday changelog"]
    H --> R["10.3 Reference pages<br/>where to look things up"]
    R -.->|new feature or problem| H
```

## Key ideas

- **`/usage` daily.** Act on its recommendations; watch background work.
- **Match model and effort to the task,** chosen at the start; `/clear` between tasks.
- **Five task habits:** one task per session, a check first, evidence, review the diff, corrected twice → permanent.
- **Every Monday:** `/changelog` and the What's new digest. Docs beat memory.
- **Look things up, don't guess:** ten reference pages and a debugging order (`/context` → `/status` → feature command → `--safe-mode`).

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Making your plan last](01-making-your-plan-last/README.md) | ✅ Written |
| 2 | [Daily habits](02-daily-habits/README.md) | ✅ Written |
| 3 | [Reference pages](03-reference-pages/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Check `/usage` daily for one week.
- [ ] Spend 10 minutes on the What's new digest every Monday.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/usage` (`d` / `w`) | Plan bars, attribution, recommendations, loops | 10.1 |
| `/clear`, `/compact <focus>` | Keep context small | 10.1 |
| `/rate-limit-options`, `/usage-credits` | Options at a usage limit | 10.1 |
| [Daily checklist](02-daily-habits/examples/daily-checklist.md) | The five task habits | 10.2 |
| `/doctor prompt-audit` | Find stale or conflicting instructions | 10.2 |
| `claude --version`, `/changelog` | What you have and what changed | 10.2 |
| `/context`, `/status`, `/hooks`, `/mcp`, `/permissions` | Debug what loaded and applied | 10.3 |
| `claude doctor`, `claude --safe-mode`, `claude --debug` | Shell-side diagnostics | 10.3 |
| [Full docs index](https://code.claude.com/docs/llms.txt) | Every docs page | 10.3 |

---

[⬅ Phase 9](../09-capstone/README.md) · [⬆ Playbook home](../README.md) · [Start: Making your plan last ➡](01-making-your-plan-last/README.md)
