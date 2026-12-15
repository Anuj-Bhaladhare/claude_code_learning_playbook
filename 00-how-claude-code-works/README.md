# Phase 0 — How Claude Code works

> **Status:** ✅ Written · **Time:** Days 1–3 · **Video companion (Udemy):** 65–68, 10, 14, 15

## Goal

Learn the mental model of the tool before you touch any settings: what Claude Code is, how it works on a task, where its rules come from, and how to brief it well. By the end you can explain why a session went well or badly, and what to change.

## Why this phase matters

Almost every bad session comes from not understanding how the tool works. People who skip this phase treat Claude Code like a chat window. They paste code into it, dictate steps, write must-never rules as polite requests, and blame "the AI" when things break.

The rest of the playbook builds on the ideas here. Phase 2's `CLAUDE.md` and permissions, Phase 4's feature loop and Phase 6's hooks all apply the concepts from this phase.

## Before you start

- You know git, a terminal, and at least one programming language well.
- Installing Claude Code is **optional** for this phase; it's covered in [Phase 1](../01-install-interfaces-sessions/README.md). If you have it, do the hands-on examples now. If not, read this phase first, then come back to the examples after step 1.1.
- Pick a **practice project** (step 0.1 helps you choose). You'll use it in every phase.

## Big picture

```mermaid
flowchart LR
    S1["0.1 What it is<br/>an agent, not a chat"] --> S2["0.2 The agentic loop<br/>gather → act → verify"]
    S2 --> S3["0.3 The harness<br/>model reasons, tools act"]
    S3 --> S4["0.4 Two kinds of rules<br/>followed vs enforced"]
    S4 --> S5["0.5 Why sessions fail<br/>four causes, four fixes"]
    S5 --> S6["0.6 Delegate<br/>goal, context, constraints, done"]
```

Steps 0.1–0.3 explain **how the tool works**. Steps 0.4–0.6 turn that into **how you work with it**.

## Key ideas

- **Claude Code is an agent.** It reads, edits, runs and checks on its own. Your job shifts from writing code to specifying, checking and reviewing it.
- **Every task runs the agentic loop:** gather context → take action → verify results, repeated until done. You can steer it at any point with `Esc` or a queued message.
- **The model reasons; the harness acts.** Tools, permissions, checkpoints and context are all harness features, and they're what you'll configure.
- **Rules come in two kinds.** Prompts and `CLAUDE.md` are guidelines the model weighs; hooks, deny rules and managed settings are guarantees the harness enforces.
- **Bad sessions have four causes:** missing information, no check, an unenforced rule, or a costly default. Diagnose before you re-prompt.
- **Delegate, don't dictate.** Be precise about the outcome and leave the steps to Claude.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [What is Claude Code](01-what-is-claude-code/README.md) | ✅ Written |
| 2 | [The agentic loop](02-the-agentic-loop/README.md) | ✅ Written |
| 3 | [The harness and its tools](03-the-harness-and-tools/README.md) | ✅ Written |
| 4 | [Deterministic vs model-followed rules](04-deterministic-vs-model-followed-rules/README.md) | ✅ Written |
| 5 | [Why sessions go wrong](05-why-sessions-go-wrong/README.md) | ✅ Written |
| 6 | [Delegate, don't dictate](06-delegate-dont-dictate/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Read the four docs pages for this phase ([Overview](https://code.claude.com/docs/en/overview.md), [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md), [Best practices](https://code.claude.com/docs/en/best-practices.md), [Glossary](https://code.claude.com/docs/en/glossary.md)) and write a one-paragraph summary of the agentic loop in your own words.
- [ ] Run `/powerup` and finish the first lessons.
- [ ] Write down three rules for your practice project that must never be broken, each with the mechanism that will enforce it. You'll enforce them in Phase 6.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `claude` | Start an interactive session in the current folder | 0.1 |
| `/model` | See or switch the model | 0.1 |
| `Esc` | Stop Claude now, keeping the work so far | 0.2 |
| Type + `Enter` while Claude works | Queue a correction without stopping it | 0.2 |
| `Esc` `Esc` (empty input) | Open the rewind menu | 0.2 |
| `/context` | See what's using the context window | 0.2 |
| `Ctrl+O` | Open the transcript viewer to see every tool call | 0.3 |
| `Shift+Tab` | Cycle permission modes | 0.3 |
| `permissions.deny` in `.claude/settings.json` | Block a tool use in every mode | 0.4 |
| `/usage` | See where time and tokens went | 0.5 |
| `/clear` | Start fresh; use it after two failed corrections | 0.5 |
| `/powerup` | Interactive lessons | 0.6 |
| Goal + context + constraints + done | The shape of a good prompt | 0.6 |

---

[⬅ Playbook home](../README.md) · [⬆ Playbook home](../README.md) · [Start: What is Claude Code ➡](01-what-is-claude-code/README.md)
