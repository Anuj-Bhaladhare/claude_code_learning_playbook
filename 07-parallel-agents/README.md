# Phase 7 — Parallel agents

> **Status:** ✅ Written · **Time:** Week 9 · **Video companion (Udemy):** 100–106, 89

## Goal

Run several streams of work at once without collisions, and know when it's worth the extra usage. By the end of week 9 you have a read-only reviewer subagent, you've shipped two features from parallel worktrees, and you've measured whether teams, workflows and `/batch` beat a single session on your own code.

## Why this phase matters

Everything so far used one Claude doing one thing. Real work often splits: research that would flood your context, independent features, reviews from several angles, the same change in 200 files. Claude Code has six ways to split it, and picking the wrong one either wastes your limit or produces colliding edits.

The skill in this phase isn't "use more agents". It's knowing **who should coordinate**, **how to keep workers from colliding**, and **when one session is still best**.

## Before you start

- Finish [Phase 6](../06-extending-claude-code/README.md): custom subagents build on skills and hooks.
- Have a practice project on GitHub with at least one `SPEC.md` from Phase 4 and branch protection on `main` (Phase 5).
- Check your version (`claude --version`). Agent view is a research preview, agent teams are experimental, and on Pro dynamic workflows must be turned on in `/config`.
- Keep an eye on `/usage`: parallel work draws on your limit faster.

## Big picture

```mermaid
flowchart LR
    C["7.1 Choose<br/>who coordinates?"] --> SA["7.2 Subagents<br/>Claude delegates"]
    C --> WT["7.3 Worktrees<br/>you run sessions"]
    C --> AV["7.4 Agent view<br/>you hand off"]
    C --> AT["7.5 Agent teams<br/>a lead supervises"]
    C --> WF["7.6 Workflows + /batch<br/>a script runs many"]
    WT -.isolation.-> AV
    WT -.isolation.-> WF
```

Step 7.1 is the decision guide. Steps 7.2–7.6 each cover one approach, ordered from the most common (subagents) to the most powerful and expensive (workflows). Worktrees (7.3) are the isolation layer that agent view and `/batch` use automatically.

## Key ideas

- **Pick by who coordinates.** Claude in one conversation → subagents. You → worktrees or agent view. A lead Claude → agent teams. A script → dynamic workflows.
- **Isolate before you parallelize.** Two workers on the same file collide. Worktrees isolate sessions and subagents; agent teams don't, so split file ownership.
- **Tools are enforced; prompts are requests.** A reviewer with `tools: Read, Grep, Glob` can't edit, and the harness guarantees it. Add `Bash` and it can.
- **Parallel saves time, not tokens.** Every session, teammate and subagent uses the same limits. Subagents can lower total usage by keeping your main context small; teams and workflows raise it.
- **You're still the reviewer.** More agents means more code to review. Size the run to your review capacity.

## Steps in this phase

Read them in order.

| # | Step | Status |
| --- | --- | --- |
| 1 | [Choosing a parallel approach](01-choosing-a-parallel-approach/README.md) | ✅ Written |
| 2 | [Custom subagents](02-custom-subagents/README.md) | ✅ Written |
| 3 | [Parallel sessions with worktrees](03-worktrees/README.md) | ✅ Written |
| 4 | [Agent view](04-agent-view/README.md) | ✅ Written |
| 5 | [Agent teams](05-agent-teams/README.md) | ✅ Written |
| 6 | [Dynamic workflows and /batch](06-workflows-and-batch/README.md) | ✅ Written |

## Phase checklist

Tick these before moving to the next phase.

- [ ] Build a read-only reviewer subagent and use it on a PR against its `SPEC.md`.
- [ ] Ship two features in parallel worktrees and merge both cleanly.
- [ ] Use `/batch` for one mechanical change across many files.
- [ ] Try one agent-team or dynamic-workflow run and write three sentences on whether it beat a single session.

## Phase cheat sheet

| Item | What it does | Step |
| --- | --- | --- |
| `/tasks` | Background work in this session, including finished subagents | 7.1 |
| `.claude/agents/<name>.md` | A custom subagent | 7.2 |
| `tools: Read, Grep, Glob`, `model: haiku` | Enforced read-only; cheap model | 7.2 |
| `@"name (agent)" <task>`, `/subtask <task>` | Run a subagent; start a fork | 7.2 |
| `claude --worktree <name>` | Session in its own checkout | 7.3 |
| `.worktreeinclude`, `worktree.baseRef` | Copy gitignored files; choose base commit | 7.3 |
| `claude agents`, `claude --bg "<prompt>"` | Agent view; dispatch from the shell | 7.4 |
| `Space` / `→` / `←` | Peek / attach / detach | 7.4 |
| `/bg`, `/fork` | Background this session; copy it | 7.4 |
| `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` | Turn on agent teams | 7.5 |
| "Let @<session> know ...", `/list-agents` | Cross-session messaging | 7.5 |
| "use a workflow to ...", `/workflows` | Dynamic workflows | 7.6 |
| `/batch <instruction>` | 5–30 worktree units, one PR each | 7.6 |

---

[⬅ Phase 6](../06-extending-claude-code/README.md) · [⬆ Playbook home](../README.md) · [Start: Choosing a parallel approach ➡](01-choosing-a-parallel-approach/README.md)
