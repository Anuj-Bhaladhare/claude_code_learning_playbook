# Phase 4 — The everyday engineering workflow

> **Status:** ✅ Written · **Time:** Weeks 4–5 · **Video companion (Udemy):** 81, 75

## Goal

Ship real features with a disciplined loop: spec, plan, test first, implement against a check, verify the real app. By the end of week 5 you've shipped several features this way, fixed a bug test-first, done a behaviour-preserving refactor, and used `/goal` for a longer task.

## Why this phase matters

This is the turning point of the playbook, from learning the tool to **engineering with it**. It's what separates a senior engineer from a vibe coder. Phases 0–3 taught you how Claude Code works and how to configure it. This phase teaches the discipline that makes its output trustworthy: you own the spec, the checks and the review; Claude writes most of the code.

Spend two full weeks here, on real features. The habits only stick through repetition.

## Before you start

- Finish Phases [0](../00-how-claude-code-works/README.md)–[3](../03-context-models-and-cost/README.md). You'll use plan mode, permissions, `/clear`, `/compact`, model and effort choices constantly.
- Your practice project needs a working test command, a typecheck or lint, and a way to run the app.
- Have a short list of real features and bugs to work through.

## Big picture

```mermaid
flowchart LR
    R["4.1 Recipes<br/>4.2 Best practices"] --> L["4.3 The feature loop"]
    L --> S["4.4 Spec + plan"]
    L --> T["4.5 Test first + verify"]
    L --> G["4.6 /goal"]
    R --> P["4.7 Prompting habits"]
    L --> B["4.8 Large codebases"]
```

Steps 4.1–4.2 give you the **building blocks**: prompt recipes and the three core practices. Step 4.3 assembles them into the **feature loop**. Steps 4.4–4.6 go deep on its key steps. Step 4.7 sharpens your **prompts**, and 4.8 scales everything to **big repositories**.

## Key ideas

- **The feature loop for every non-trivial change:** branch → spec → plan → test first → implement against the check → verify the real app → review and ship.
- **Tell Claude what it can't see; give it a check to run; steer early.** After two failed corrections, `/clear` and write a better prompt.
- **A test you've seen fail is the best definition of done.** Implement against it, ask for evidence, then verify the real app with `/verify`.
- **`/goal` keeps Claude working until a measurable condition holds**, judged by a separate model that only sees the conversation.
- **Good prompts follow six patterns:** outcome, check, reference, measurable target, artifact, answer format. Repeated corrections become permanent `CLAUDE.md` rules.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Common workflows](01-common-workflows/README.md) | ✅ Written |
| 2 | [Best practices, second read](02-best-practices-deep-dive/README.md) | ✅ Written |
| 3 | [The feature loop](03-the-feature-loop/README.md) | ✅ Written |
| 4 | [Specs and plan mode](04-spec-and-plan-mode/README.md) | ✅ Written |
| 5 | [Test first and verify](05-test-first-and-verification/README.md) | ✅ Written |
| 6 | [Keep Claude working toward a goal](06-the-goal-command/README.md) | ✅ Written |
| 7 | [Prompting habits and the prompt library](07-prompting-habits/README.md) | ✅ Written |
| 8 | [Large codebases and monorepos](08-large-codebases/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Ship three features with the full loop, each as its own branch and PR.
- [ ] Fix one real bug test-first: the failing test is committed before the fix.
- [ ] Do one refactor across 5+ files with no behaviour change, proven by the same tests passing before and after.
- [ ] Use `/goal` once on a longer task and read how it decided it was done.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `give me an overview of this codebase` | Orientation recipe | 4.1 |
| `@path` | Hand Claude a file or folder | 4.1 |
| Pre-task checklist | Can't see? Check? Steering? | 4.2 |
| `git switch -c <b>`; `claude -n <b>` | One feature, one branch, one session | 4.3 |
| "Interview me until you could write the spec, then write it to SPEC.md." | Spec by interview | 4.4 |
| `Shift+Tab` → `⏸ plan mode on`, `/plan <task>`, `Ctrl+G` | Plan mode; edit the plan | 4.4 |
| "Write a failing test… show me it fails." | Test first | 4.5 |
| "Make it pass… run the suite and typecheck; show me the output." | Implement against the check | 4.5 |
| `/verify`, `/run`, `/run-skill-generator` | Check the real app | 4.5 |
| `/goal <condition>`, `/goal`, `/goal clear` | Work until a condition holds | 4.6 |
| "add a rule to CLAUDE.md so this stops happening" | Make a correction permanent | 4.7 |
| `claude --add-dir`, `claudeMdExcludes`, `worktree.sparsePaths` | Large-repo focus | 4.8 |

---

[⬅ Phase 3](../03-context-models-and-cost/README.md) · [⬆ Playbook home](../README.md) · [Start: Common workflows ➡](01-common-workflows/README.md)
