# Phase 3 — Context, models, effort and cost

> **Status:** ✅ Written · **Time:** Week 3 · **Video companion (Udemy):** 81–84, 119–129

## Goal

Learn what every request costs and how to keep sessions focused, so your plan lasts the week. By the end of week 3 you can read `/context` and `/usage`, explain what breaks the prompt cache, pick a model and effort level per task, and name your own two most expensive habits.

## Why this phase matters

This phase finishes the **beginner** section of the playbook. It fixes the last of the four causes of a bad session ([0.5](../00-how-claude-code-works/05-why-sessions-go-wrong/README.md)): *"Claude got it right, but it took more time, tokens, or permission prompts than the task was worth."*

On a Pro plan, these habits decide whether you hit your limits by midweek. They also improve quality: a focused context, the right effort and a fitting response style make Claude better as well as cheaper.

## Before you start

- Finish [Phase 2](../02-memory-and-configuration/README.md). A short `CLAUDE.md` and sensible permissions are assumed.
- Have a week of normal work ahead on your practice project, for the usage log in step 3.4.

## Big picture

```mermaid
flowchart LR
    S1["3.1 Context window<br/>what's on the desk"] --> S2["3.2 Prompt caching<br/>what gets reused"]
    S2 --> S3["3.3 Models and effort<br/>who works, how hard"]
    S3 --> S4["3.4 Costs and usage<br/>measure and reduce"]
    S4 --> S5["3.5 Output styles<br/>how Claude responds"]
```

Steps 3.1–3.2 explain **what you pay for** on every turn. Step 3.3 covers the **two dials** you control. Step 3.4 turns it into **measurement and habits**. Step 3.5 shapes the **output side**.

## Key ideas

- **Every turn re-sends the whole context.** Old, unrelated history costs you on every turn. `/clear` between tasks is free.
- **The cache rewards stable sessions.** Pick model (and fast mode) at the start, compact at natural breaks, and rewind instead of correcting forward.
- **Defaults are good.** Opus 5.5 at `medium` effort fits most work. Lower effort for quick back-and-forth, raise it (or use `ultrathink`) where edge cases hide, and use Sonnet and Haiku for routine and simple jobs.
- **Measure, then change.** `/context` shows what's on the desk; `/usage` shows where usage went and recommends fixes.
- **Shape responses on purpose.** Concise to execute, Explanatory or Learning to learn; custom styles keep `keep-coding-instructions: true` for coding work.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [The context window](01-the-context-window/README.md) | ✅ Written |
| 2 | [Prompt caching](02-prompt-caching/README.md) | ✅ Written |
| 3 | [Models and effort](03-models-and-effort/README.md) | ✅ Written |
| 4 | [Managing costs and usage](04-managing-costs/README.md) | ✅ Written |
| 5 | [Output styles](05-output-styles/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Run `/context` at the start and end of a session and note what grew.
- [ ] Do the same small task at `/effort low` and `/effort high`, and compare quality, time and `/usage`.
- [ ] Keep a one-week usage log (task, model, effort, share of limit) and find your two most expensive habits.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/context` | What's using the context window | 3.1 |
| `/clear` | Fresh context; old session saved; costs nothing | 3.1 |
| `/compact <focus>` | Summarise, keeping what you name | 3.1 |
| `# Compact instructions` in `CLAUDE.md` | Standing guidance for compaction | 3.1 |
| `/autocompact` | Show or change when compaction starts (near 400K by default on 1M models) | 3.1 |
| `/usage` → Prompt cache | Hit ratio, misses, warm/cold | 3.2 |
| 1 hour / 5 minutes | Cache lifetime: subscription / API key | 3.2 |
| `/model`, `claude --model` | Choose the model (at session start) | 3.3 |
| `/effort`, `claude --effort` | Choose effort (`low` → `max`; default `medium` on 5.5 models) | 3.3 |
| `ultrathink` | Deeper reasoning for one turn | 3.3 |
| `/usage` (`d`/`w`, `f`) | Breakdown by day/week; apply fixes | 3.4 |
| `/tasks` | Find and stop background work | 3.4 |
| `/output-style <name>` | Concise, Explanatory, Learning, Proactive, Default or custom | 3.5 |

---

[⬅ Phase 2](../02-memory-and-configuration/README.md) · [⬆ Playbook home](../README.md) · [Start: The context window ➡](01-the-context-window/README.md)
