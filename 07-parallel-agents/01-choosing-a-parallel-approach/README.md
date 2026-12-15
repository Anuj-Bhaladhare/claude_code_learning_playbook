# 7.1 Choosing a parallel approach

> **Phase 7 · Parallel agents** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~10 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code can run several streams of work at once in five ways: **subagents**, **agent view**, **agent teams**, **dynamic workflows** and **projects** (cloud). Three tools support them: **worktrees**, **cross-session messaging** and **`/batch`**.
- Pick by **who coordinates the work**: Claude inside one conversation (subagents), you (agent view, or sessions you run yourself in worktrees), a lead Claude supervising workers (agent teams), or a script (dynamic workflows).
- Then ask two more questions: **do the workers need to talk to each other?** and **do they edit the same files?** Same files → isolate them in worktrees.
- **Parallel work multiplies token usage.** Every subagent, session and teammate sends its own requests against the same plan limits. Parallel saves *your* time, not tokens.
- Status at the time of writing: agent view is a **research preview**; agent teams are **experimental and off by default**; projects are a **public beta**.

## What it is

In plain words: so far you've worked with one Claude doing one thing at a time. That's often right. But some work splits naturally: research that reads 50 files, two unrelated features, a review from three angles, a mechanical change across 300 files. Claude Code has several ways to split it, and they differ in **who is in charge**.

The docs: *"Claude Code has five ways to work on several tasks at once: subagents, agent view, agent teams, dynamic workflows, and projects. They differ in how involved you stay, from steering each conversation yourself to letting Claude coordinate a group of workers, and in whether the work runs on your machine or in the cloud."*

| Approach | What it gives you | Use it when | Step |
| --- | --- | --- | --- |
| **Subagents** | Workers inside one session that do a side task in their own context and return a summary | A side task would flood your conversation with searches, logs or file contents | [7.2](../02-custom-subagents/README.md) |
| **Agent view** (`claude agents`) | One screen to dispatch and monitor background sessions. Research preview | Several independent tasks you hand off and check on | [7.4](../04-agent-view/README.md) |
| **Agent teams** | Coordinated sessions with a shared task list and messaging, managed by a lead. Experimental, off by default | Claude should split a project, assign pieces and keep workers in sync | [7.5](../05-agent-teams/README.md) |
| **Dynamic workflows** | A script that runs many subagents and cross-checks their results | Too big for a handful of subagents, or findings you want verified against each other | [7.6](../06-workflows-and-batch/README.md) |
| **Projects** | One ongoing conversation at claude.ai/code or the desktop app that starts parallel cloud **threads**. Public beta | Work over days or weeks that should keep running when your machine is off | — |

And the support tools:

| Tool | What it does | Step |
| --- | --- | --- |
| **Worktrees** | A separate git checkout per session, so parallel sessions don't edit the same files | [7.3](../03-worktrees/README.md) |
| **Cross-session messaging** | Lets Claude message your other sessions (same machine, another machine, or the cloud) | [7.5](../05-agent-teams/README.md) |
| **`/batch`** | A skill that splits one big change into 5–30 worktree-isolated subagents | [7.6](../06-workflows-and-batch/README.md) |

This playbook skips projects: they run in the cloud and are covered by the claude.ai docs. Everything else runs in your terminal.

## Why it matters

Two failure stories, one for each direction.

**Too little parallelism.** A developer asked Claude to "find every place we call the payments API and check error handling". Claude read 60 files in the main session. By the end, the context held thousands of lines of code the developer never needed again. Every later turn paid for them ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)), and Claude's grip on the actual task loosened. One subagent would have done the reading and returned a 20-line summary.

**Too much parallelism.** Another developer started an agent team of six to build "the settings page". Three teammates edited the same `SettingsForm.tsx` and overwrote each other. The run used about six times the tokens of a single session and produced a worse result. The work wasn't parallel to begin with.

Choosing the approach is a design decision, like choosing between a function call, a background job and a message queue.

## How it works

### The three questions

```mermaid
flowchart TD
    Q1{Who should coordinate?}
    Q1 -->|Claude, inside my conversation| SA[Subagents]
    Q1 -->|Me: I hand off and check back| AV[Agent view]
    Q1 -->|Me: I run each session myself| WT[Sessions in worktrees]
    Q1 -->|A lead Claude supervising workers| AT[Agent teams]
    Q1 -->|A script, at scale| DW[Dynamic workflow]
    SA & AV & WT & AT & DW --> Q2{Do the tasks touch<br/>the same files?}
    Q2 -->|yes| ISO[Isolate with worktrees,<br/>or split file ownership]
    Q2 -->|no| GO[Run them]
```

**1. Who coordinates?** (from the docs)

- *"Claude delegates and collects results inside one conversation: subagents"*
- *"You hand off independent tasks and check back later: agent view"*
- *"Claude plans, assigns, and supervises a group of workers: agent teams"*
- *"A script holds the plan instead of Claude's turn-by-turn judgment: dynamic workflows"*

**2. Do the workers need to talk to each other?**

| Approach | How results flow |
| --- | --- |
| Subagents | Report back to the conversation that started them |
| Agent view sessions | Report only to you (Claude can relay between them with cross-session messaging) |
| Agent teams | Teammates message each other directly and share a task list |
| Dynamic workflows | Results live in script variables; the script combines them |

**3. Do the tasks touch the same files?** *"Isolate the work with worktrees."* Subagents and sessions you run yourself can each get a worktree, and agent view sessions move into one automatically before editing. But *"Agent teams don't isolate teammates in worktrees, so partition the work so each teammate owns a different set of files."*

### What it costs

The docs' one cost rule: *"Running several sessions or subagents at once multiplies token usage."* Details from each feature's page:

| Approach | Cost profile |
| --- | --- |
| Subagent | Its own requests, against the same limits. Cheaper than main-session work when it keeps bulky output out of your context. A **fork** reuses your prompt cache, so it's cheaper than a fresh subagent for tasks needing the same context. |
| Agent view session | A full session. *"Each session uses your subscription quota independently."* |
| Agent team | *"Higher: each teammate is a separate Claude instance."* Usage scales with the number of teammates. |
| Dynamic workflow | *"A single run can use meaningfully more tokens than working through the same task in conversation."* |

Two consequences for a Pro plan ([3.4](../../03-context-models-and-cost/04-managing-costs/README.md)):

- Parallel work finishes sooner in wall-clock time but **uses your limit faster**: every running session, teammate or subagent draws on the same quota at once.
- Subagents are the exception that can *save* tokens overall: they keep your main context small, so later turns cost less.

### Checking on running work

| You used | Check with |
| --- | --- |
| Anything in the background of this session | `/tasks` |
| A named background subagent | Type `@` and the first letter of its name |
| Background sessions | `claude agents` (from the shell) |
| Dynamic workflows | `/workflows` |

### Related features that aren't "parallel agents"

- A **background bash command** (`Ctrl+B`, [1.3](../../01-install-interfaces-sessions/03-interactive-mode/README.md)) runs one shell command without blocking. No agent.
- A **forked subagent** inherits your whole conversation instead of starting fresh. Start one with `/subtask <task>` (7.2).
- **`/fork`** copies your whole session into a new background session that runs alongside it (7.4).
- A **cloud scheduled task** runs a session on a schedule, not in parallel (Phase 8).

## Hands-on example

Classify five real tasks before you start any. For each, answer the three questions.

| Task | Who coordinates? | Talk to each other? | Same files? | Choice |
| --- | --- | --- | --- | --- |
| "Find every caller of `chargeCustomer` and summarize how errors are handled" | Claude | No | Read-only | **Subagent** (Explore) |
| "Build the CSV export feature" and, separately, "fix the timezone bug in reports" | You | No | No, if they really are separate | **Two sessions in worktrees**, or **agent view** |
| "Review PR #142 for security, performance and test coverage" | A lead Claude | Useful: reviewers can challenge each other | Read-only | **Agent team** of three (if enabled), or three subagents |
| "Audit every route under `src/routes/` for missing auth checks, and verify each finding" | A script | Findings cross-checked | Read-only | **Dynamic workflow** |
| "Rename `userId` to `accountId` in 200 files" | Claude splits it | No | Many files, split by unit | **`/batch`** |

Then write down, for the two tasks you'll actually do this week, which approach you'll use and why. You'll run them in the steps that follow.

## Use cases

| Situation | Approach | Why not something else |
| --- | --- | --- |
| Research that reads many files | Subagent | A team or workflow is overkill; the main session would fill its context |
| A fresh pair of eyes on your diff | Read-only reviewer subagent ([7.2](../02-custom-subagents/README.md)) | It hasn't seen your reasoning, so it's not biased by it |
| Two or three features at once that you steer | Worktree sessions | Teams don't isolate files |
| Long tasks you start and check on later | Agent view | You don't want a terminal per task |
| A debate between competing hypotheses | Agent team | Teammates can challenge each other; subagents can't |
| A codebase-wide audit or 500-file migration | Dynamic workflow | Too big to coordinate turn by turn |
| One mechanical change across many files | `/batch` | Packages the split, worktrees and PRs for you |

## Common mistakes

- **Parallelizing sequential work.** → Step B needs step A's output, so workers wait or guess. **Fix:** if tasks depend on each other, one session (maybe with subagents) is faster.
- **Parallel workers on the same files without isolation.** → Edits overwrite each other. **Fix:** worktrees, or explicit file ownership in agent teams.
- **Expecting smarter answers from more agents.** → The syllabus is blunt: subagents *"don't produce 'smarter' answers"*. **Fix:** use parallel work for **context isolation, independence and speed**, not quality.
- **Forgetting the bill.** → A team of five on a Pro plan eats your weekly limit in a morning. **Fix:** start with subagents; use teams and workflows for work that justifies them; try workflows on a small slice first.
- **Using an experimental feature for production-critical work.** → Agent teams have *"known limitations around session resumption, task coordination, and shutdown behavior"*. **Fix:** use them for research and review first.

## Senior-engineer tips

- **Default to one session.** Reach for parallelism when a concrete problem appears: context flooding (subagent), waiting on long tasks (agent view), true independence (worktrees).
- **Isolation before speed.** The first question for any parallel run is "what happens if two workers touch the same file?" Answer it before you start.
- **You're still the reviewer.** Five agents produce five times the code to review. Plan your review capacity, not just your agent count.
- **Measure.** After a parallel run, compare with how long and how many tokens the single-session version would have taken (`/usage`). Keep the approaches that pay off for *your* work.

## Try it yourself

- [ ] Fill the hands-on table for five tasks from your own backlog. *(done when: each task has an approach and a one-line reason)*
- [ ] Find one recent session where your context filled with output you didn't need. *(done when: you've written which subagent would have prevented it)*
- [ ] Check which features your version has: run `claude --version`, then try `claude agents` in your shell and `/workflows` in a session. *(done when: you know which of the Phase 7 features you can use)*

## Check your understanding

1. Three tasks edit different files and you want to steer each yourself. Which approach?
2. Why does an agent team need explicit file ownership when agent view sessions don't?
3. Can parallel agents lower your token usage? When?
4. You want three reviewers to challenge each other's findings. Subagents or an agent team?
5. Which command shows background work in the current session, including finished subagents?

<details>
<summary>Answers</summary>

1. Sessions you run yourself, each in its own worktree (or agent view, if you'd rather hand them off and check back).
2. Agent view sessions move into their own worktree before editing. Agent teams don't isolate teammates in worktrees.
3. Yes, with subagents: they keep bulky output out of your main context, so every later turn in the main session is cheaper. Teams, workflows and extra sessions usually increase total usage.
4. An agent team: teammates message each other directly. Subagents only report back to the conversation that started them.
5. `/tasks`.

</details>

## Quick reference

| Need | Approach | Status (at the time of writing) |
| --- | --- | --- |
| Keep a noisy side task out of context | Subagent | Stable |
| Side task that needs the whole conversation | Fork: `/subtask <task>` | Stable |
| Hand off tasks, check back later | `claude agents`, `claude --bg` | Research preview |
| Lead + teammates who talk | Agent teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`) | Experimental, off by default |
| Many subagents from a script | Dynamic workflow ("use a workflow") | Available on paid plans; on Pro, turn on in `/config` |
| Parallel sessions without edit collisions | `claude --worktree <name>` | Stable |
| One mechanical change across many files | `/batch <instruction>` | Stable |
| Pass a finding between sessions | Cross-session messaging | Stable |
| Check on work | `/tasks`, `claude agents`, `/workflows` | — |

## Sources

**Official docs:**

- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): the five approaches, support tools, choosing an approach, checking on running work, cost note
- [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md), [Manage multiple agents with agent view](https://code.claude.com/docs/en/agent-view.md), [Orchestrate teams of Claude Code sessions](https://code.claude.com/docs/en/agent-teams.md), [Orchestrate subagents at scale with dynamic workflows](https://code.claude.com/docs/en/workflows.md): cost details and status labels

**Video companion (Udemy):** 89

---

[⬅ Phase 7 overview](../README.md) · [⬆ Phase 7](../README.md) · [Custom subagents ➡](../02-custom-subagents/README.md)
