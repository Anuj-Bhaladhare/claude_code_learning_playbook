# Phase 8 — Automation: scripts, schedules, CI and the Agent SDK

> **Status:** ✅ Written · **Time:** Week 10 · **Video companion (Udemy):** 109–111, Role Play 25

## Goal

Make Claude work when you aren't there: in scripts, on a schedule, on GitHub and inside your own programs, safely. By the end of week 10 you have a headless script with caps, a `@claude` workflow on your repo, a cloud task you've watched for three runs, and a checklist you apply before anything runs unattended.

## Why this phase matters

Everything until now needed you at the keyboard. Automation removes that, which is powerful and risky in equal measure: a mistake you'd catch in one message during a session can run all night unattended.

This phase teaches the tools (`claude -p`, `/loop`, cloud scheduled tasks, GitHub Actions, the Agent SDK) and, just as important, the discipline around them: a clear done condition, a real check, limited access, caps, and a person who signs off.

## Before you start

- Finish [Phase 7](../07-parallel-agents/README.md).
- Practice repo on GitHub, `gh` signed in, and `main` protected by a branch rule **with bypass turned off** ([5.2](../05-review-prs-and-security/02-ship-and-steward/README.md)).
- `jq` installed (the scripts parse JSON).
- Know which features use your **Pro plan** (`claude -p` without `--bare`, `/loop`, cloud tasks, GitHub Actions with a subscription token) and which need an **API key** (`--bare`, the Agent SDK).

## Big picture

```mermaid
flowchart LR
    H["8.1 claude -p<br/>scripts and CI"] --> L["8.2 /loop + Desktop<br/>your machine"]
    L --> C["8.3 Cloud tasks<br/>laptop closed"]
    C --> G["8.4 GitHub Actions<br/>@claude on the repo"]
    H --> S["8.5 Agent SDK<br/>your own programs"]
    H & L & C & G & S --> X["8.6 Five questions<br/>before any unattended run"]
```

Step 8.1 is the foundation: everything else runs Claude Code non-interactively. Steps 8.2–8.5 move the work further from your keyboard. Step 8.6 is the safety checklist for all of them.

## Key ideas

- **`claude -p` is Claude Code as a command.** Pre-approve tools (`--allowedTools`), set a mode (`dontAsk`), cap it (`--max-turns`, `--max-budget-usd`), and ask for a checkable result (OK/FAIL or `--json-schema`).
- **Pick where a job runs by what it needs:** your open session (`/loop`), your machine (Desktop), the cloud with your laptop closed (cloud tasks), or your CI (GitHub Actions).
- **Automation acts as you.** Cloud tasks and subscription-token workflows use your account and your plan. Branch rules your account can bypass don't stop them.
- **The SDK is for building tools.** API-key billing, your own code around the agent loop, and isolation plus a credential proxy when deployed.
- **Five questions, every time:** done, check, touch, stops, sign-off. Prefer deterministic answers, and watch the first runs.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Headless mode](01-headless-mode/README.md) | ✅ Written |
| 2 | [/loop and local scheduling](02-loop-and-local-scheduling/README.md) | ✅ Written |
| 3 | [Cloud scheduled tasks (routines)](03-cloud-scheduled-tasks/README.md) | ✅ Written |
| 4 | [GitHub Actions](04-github-actions/README.md) | ✅ Written |
| 5 | [The Agent SDK](05-agent-sdk/README.md) | ✅ Written |
| 6 | [Safety for unattended runs](06-unattended-run-safety/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Write a script that runs `claude -p` over 3 files, then over the whole folder, with a turn cap and an OK/FAIL reply.
- [ ] Install the GitHub app on your practice repo and merge one `@claude` PR after your own review.
- [ ] Create one cloud scheduled task, such as a weekly dependency-update PR, and watch its first three runs.
- [ ] Optional: build a small Agent SDK script, such as a changelog writer.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `claude -p "<prompt>" --output-format json` | One non-interactive run, JSON result | 8.1 |
| `--allowedTools`, `--permission-mode dontAsk` | What an unattended run may do | 8.1 |
| `--max-turns`, `--max-budget-usd` | Caps (print mode) | 8.1 |
| `--bare` + `ANTHROPIC_API_KEY` | Minimal, fast, API-billed runs | 8.1 |
| `/loop [interval] [prompt]`, `.claude/loop.md` | Repeat a prompt in your session | 8.2 |
| "remind me at 3pm to ..." | One-time reminder | 8.2 |
| `/schedule`, claude.ai/code/routines | Cloud scheduled tasks (research preview) | 8.3 |
| `/install-github-app`, `@claude` | Claude in GitHub issues and PRs | 8.4 |
| `claude setup-token`, `CLAUDE_CODE_OAUTH_TOKEN` | Subscription token for CI | 8.4 |
| `pip install claude-agent-sdk`, `query(...)` | Agent SDK | 8.5 |
| Done / check / touch / stops / sign-off | Before any unattended run | 8.6 |

---

[⬅ Phase 7](../07-parallel-agents/README.md) · [⬆ Playbook home](../README.md) · [Start: Headless mode ➡](01-headless-mode/README.md)
