# Phase 5 — Code review, pull requests and security

> **Status:** ✅ Written · **Time:** Week 6 · **Video companion (Udemy):** 132–142 (related)

## Goal

Add independent review, a PR flow and security checks to every change. By the end of week 6, every change you make gets reviewed by something other than its author, ships through a watched PR that you merge yourself, and is checked for security problems at the right depth.

## Why this phase matters

A senior engineer never merges code that only its author has looked at, and with Claude Code the "author" is often an agent. This phase completes step 7 of the [feature loop](../04-everyday-engineering-workflow/03-the-feature-loop/README.md) and the **intermediate** section of the playbook.

It also adds the security side. AI-written code can introduce vulnerabilities as fast as features, and your security team will want answers about where code goes and what stops harmful actions.

## Before you start

- Finish [Phase 4](../04-everyday-engineering-workflow/README.md): you'll review the PRs you shipped there.
- Have your practice repo on GitHub with `gh` installed and signed in (`gh auth login`).
- Protect `main` with a branch rule that requires a review and passing checks (step 5.2 explains why).
- A claude.ai sign-in for ultrareview (step 5.3).

## Big picture

```mermaid
flowchart LR
    C[Your change] --> L["5.1 /code-review<br/>independent local review"]
    L --> S["5.2 /ship<br/>PR + review + watch"]
    S --> M[You merge]
    L -.->|risky or big| U["5.3 /code-review ultra<br/>verified cloud review"]
    C -.-> SEC["5.4 Security guidance<br/>/security-review, scans"]
    SEC -.-> L
    O["5.5 Security model + data<br/>5.6 Managed Code Review"] -.-> M
```

Steps 5.1–5.3 are **review**, at increasing depth. Step 5.2 is the **PR flow**. Step 5.4 is **security checks**. Steps 5.5–5.6 give you the **context**: how Claude Code protects you, where data goes, and the organization-level reviewer.

## Key ideas

- **Independent review, every change.** `/code-review` runs in its own context, looks for correctness bugs, and ranks findings Important, Pre-existing or Nit. Decide per finding and write down why.
- **`/ship` handles the last mile; you merge.** It commits, opens the PR, reviews it and watches checks and comments for up to seven days. Branch protection on `main` is your real safety net.
- **Escalate by risk.** Use local review for everything. Use ultrareview (a fleet of agents, verified findings, about 5–15 minutes, 3 free runs then credits) for substantial changes.
- **Security in layers:** guidance while writing, `/security-review` on branches, periodic scans with patches you apply yourself, and every fix gets a regression test.
- **Know the model:** permissions are the foundation; prompt injection is real; consumer vs commercial terms decide training and retention; transcripts are plaintext on your disk.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Local review with /code-review](01-local-code-review/README.md) | ✅ Written |
| 2 | [/ship and /steward](02-ship-and-steward/README.md) | ✅ Written |
| 3 | [Ultrareview](03-ultrareview/README.md) | ✅ Written |
| 4 | [Security guidance and scans](04-security-scanning/README.md) | ✅ Written |
| 5 | [Security model and data usage](05-security-model-and-data/README.md) | ✅ Written |
| 6 | [Managed Code Review](06-managed-code-review/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Run `/code-review` on each Phase 4 PR and record which findings you accepted and why.
- [ ] Ship one feature end to end with `/ship` and merge it yourself.
- [ ] Run a security scan and fix every high-severity finding with a regression test.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/code-review [level] [--fix] [target]` | Independent correctness review | 5.1 |
| `REVIEW.md` | Review priorities for your repo | 5.1, 5.6 |
| `/simplify` | Cleanup-only review | 5.1 |
| `/ship [level] [pr] [+bot]` | Commit, PR, review, watch | 5.2 |
| `/steward`, `/ship stop`, `/ship terms` | Watch an existing PR; stop; see the limits | 5.2 |
| `/code-review ultra [base\|PR#] [--post]` | Verified cloud review | 5.3 |
| `/plugin install security-guidance@claude-plugins-official` | Security warnings while Claude writes | 5.4 |
| `/security-review` | Security pass on the current branch | 5.4 |
| `/claude-security` | Multi-agent vulnerability scan and patches | 5.4 |
| `DISABLE_TELEMETRY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | Telemetry opt-outs | 5.5 |
| `@claude review` | Trigger managed Code Review on a PR | 5.6 |

---

[⬅ Phase 4](../04-everyday-engineering-workflow/README.md) · [⬆ Playbook home](../README.md) · [Start: Local review with /code-review ➡](01-local-code-review/README.md)
