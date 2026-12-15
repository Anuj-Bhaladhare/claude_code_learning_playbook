# 7.6 Dynamic workflows and /batch

> **Phase 7 · Parallel agents** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~14 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **dynamic workflow** is a JavaScript script that Claude writes to run **many subagents** (dozens to hundreds), then combine and **cross-check** their results. The plan lives in the script, not in Claude's turn-by-turn judgment. Start one by asking: *"use a workflow to ..."*, or put `ultracode` in your prompt.
- On **Pro**, turn workflows on first: `/config` → **Dynamic workflows**. They run in the background; watch, pause, stop and save them with **`/workflows`**.
- Workflows cost a lot: *"a single run can use meaningfully more tokens than working through the same task in conversation."* Start on a small slice.
- **`/batch <instruction>`** is a bundled skill for **large mechanical changes**: it researches the codebase, splits the work into **5 to 30 units**, shows you a plan, and after you approve runs one background subagent per unit in its **own worktree**. Each one tests and opens a PR.
- **`/tasks`** lists everything running in the background of this session; **`/workflows`** is the detailed view for workflow runs.

## What it is

In plain words: subagents let Claude hand off a few side tasks. But "audit all 140 route handlers and double-check every finding" is too big for Claude to coordinate one subagent at a time. A workflow is Claude writing a small program for the job: "for each file, start an auditor; for each finding, start a verifier; merge what survives."

The docs: *"A dynamic workflow is a JavaScript script that orchestrates many subagents at once. Claude writes the script for the task you describe, and a runtime executes it in the background while your session stays responsive."*

`/batch` is a ready-made version of the same idea for one common case: one change applied across many files, each part in its own worktree with its own PR.

| | Subagents ([7.2](../02-custom-subagents/README.md)) | Dynamic workflow | `/batch` |
| --- | --- | --- | --- |
| Who holds the plan | Claude, turn by turn | A script Claude writes | The bundled skill |
| Scale | A handful | Dozens to hundreds of agents | 5–30 units |
| Intermediate results | In Claude's context | In script variables | In each unit's branch |
| Output | Summaries back to you | One combined result | One PR (or report) per unit |
| Best for | Side tasks | Audits, migrations, cross-checked research | Large mechanical changes |

## Why it matters

A team wanted to check every API route for a missing authorization check. In one session, Claude read the first 30 routes carefully, then grew vaguer as its context filled, and reported 11 "issues". Four were false alarms, and two real ones in routes 90–140 were missed.

As a workflow, each route gets a fresh auditor with a small context, so route 140 gets the same attention as route 1. Each finding then goes to an independent verifier that tries to refute it. The report has fewer, better findings. Workflows are about **consistent attention at scale** and **verification**, not speed alone.

## How it works

### Starting a workflow

Available on all paid plans and with API access. **On Pro, turn them on from the Dynamic workflows row in `/config`.**

Ask in plain words, or include the keyword `ultracode`. Example prompts from the docs:

```text
use a workflow to audit every route handler under src/routes/ for missing authentication checks, and adversarially verify each finding before reporting it
```

```text
use a workflow to run tsc --noEmit and keep fixing the reported errors until the type check passes or two rounds in a row make no progress
```

```text
use a workflow to review every file changed in this PR for correctness issues, then merge the per-file findings into one ranked summary
```

```text
ultracode: audit every API endpoint under src/routes/ for missing auth checks
```

The `ultracode` keyword works only in prompts *you* type, not in `-p` runs or scheduled tasks. To make every prompt in a session use workflows: `/effort ultracode` (off with `/effort ultracode off`). The docs warn: *"each request uses more tokens and takes longer than the same request without a workflow."*

There's also a bundled workflow you can try: `/deep-research <question>`. It searches the web from several angles, cross-checks sources and writes a cited report.

### Approving the script

Before a workflow runs in the terminal, you get a prompt:

```text
Yes, run it
Yes, and don't ask again for <name> in <path>
View raw script
No
```

Choose **View raw script** (or `Ctrl+G` to open it in your editor) the first few times. When you're asked depends on your permission mode: in manual and accept-edits mode, every run; in auto mode, the first launch only. The agents inside a workflow use your normal permission rules, so add allow rules for tools they'll need before a long run, or the run pauses on prompts.

### What the script looks like

You don't have to write it, but you should be able to read it. A shortened example from the docs:

```javascript
export const meta = {
  name: 'audit-routes',
  description: 'Audit every route handler for missing auth checks',
}
const found = await agent('List every .ts file under src/routes/.', { schema: {...} })
const audits = await pipeline(found.files, file =>
  agent(`Audit ${file} for missing authentication checks.`, { label: file }),
)
return audits.filter(Boolean)
```

| Helper | What it does |
| --- | --- |
| `agent(prompt, options)` | Spawns one subagent. With `schema`, it returns JSON |
| `pipeline(items, fn)` | Runs one agent per item in a list |
| `parallel(tasks)` | Runs a set of agent tasks at once and waits for all |
| `phase()` | Groups agents under a title in the progress view |
| `log()` | Shows a message above the phases |

The script can't touch files or the shell itself. Only its agents do the work.

### Watching, stopping and saving: `/workflows`

```text
/workflows
```

lists running and completed runs. Select one to see its phases and agents.

| Key | Action |
| --- | --- |
| `↑` / `↓` | Select a phase or agent |
| `Enter` or `→` / `Esc` or `←` | Drill in / back out |
| `f` | Filter agents by status |
| `p` | Pause or resume the run |
| `x` | Stop the selected agent, or the whole run |
| `r` | Restart the selected running agent |
| `s` | **Save** the run's script as a command |

A saved workflow goes to `.claude/workflows/` (project, shared with the repo) or `~/.claude/workflows/` (personal), and runs as `/<name>` in future sessions, with input passed in plain words: *"Run /triage-issues on issues 1024, 1025, and 1030"*.

A run doesn't continue if you exit the session; ask Claude to relaunch it.

### Limits and cost

| Limit | Default |
| --- | --- |
| Agents running at once | Up to 16 (fewer on machines with fewer CPUs); `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` |
| `agent()` calls per run | 1,000 |
| Items in one `parallel()` or `pipeline()` | 4,096 |
| Your input during a run | None; it pauses only for permission prompts and usage-limit waits |

Cost guidance from the docs:

- *"Runs count toward your plan's usage and rate limits."*
- *"Run the workflow on a small slice first, such as one directory or a narrow question."*
- A **`Large workflow`** warning appears in the task panel when a run schedules more than 25 agents or projects more than 1.5 million tokens.
- The **size guideline** (`/config workflowSizeGuideline=small`) tells Claude how big to make workflows: `small` (under 5 agents), `medium` (under 10), `large` (under 50) or `unrestricted`. The default is `medium`, or `small` on Pro. It's advice to Claude, not a hard cap.
- Agents use your session's model unless told otherwise. Check `/model` before a big run.

To turn workflows off: the `/config` toggle, `"disableWorkflows": true` in settings, or `CLAUDE_CODE_DISABLE_WORKFLOWS=1`.

### `/batch`: large mechanical changes

```text
/batch migrate src/ from JavaScript to TypeScript
```

From the Commands reference, `/batch`:

1. *"Researches the codebase, decomposes the work into 5 to 30 independent units, and presents a plan."*
2. *"Once approved, spawns one background subagent per unit in an isolated worktree."* ([7.3](../03-worktrees/README.md))
3. *"Each subagent implements its unit, runs tests, and opens a PR or reports what happened."*

It needs a git repository (or a `WorktreeCreate` hook outside git). Because every unit gets its own worktree, units can't collide. Because every unit gets its own PR, you review them in small pieces.

**Workflow or `/batch`?** Use `/batch` when the task is *the same change in many places* and you want PRs. Use a workflow when you want *analysis or verification at scale* (audits, research, iterative fixing) and one combined result.

### Checking on everything: `/tasks`

`/tasks` lists the current session's background work, including subagents that have finished, and lets you check on, attach to or stop each item. Use it while `/batch` subagents run; use `/workflows` for a workflow run's phases and agents.

## Hands-on example

Two runs on your practice project, both deliberately small.

**Part A: a read-only workflow on a slice.**

1. On Pro, turn on workflows: `/config` → **Dynamic workflows**.
2. Start with one folder, not the whole app:

   ```text
   use a workflow to audit every route handler under src/routes/projects/ for
   missing authorization checks (can a user reach another user's project?), and
   adversarially verify each finding before reporting it. Don't change any code.
   ```

3. At the approval prompt, choose **View raw script**. Find the `pipeline(` that runs one auditor per file and the verification step. Then choose **Yes, run it**.
4. Open `/workflows`, select the run, and drill into a phase to see individual agents.
5. Read the final report. For each verified finding, decide: real or not? If real, fix it test-first in a normal session ([4.5](../../04-everyday-engineering-workflow/05-test-first-and-verification/README.md)).
6. If the workflow was useful, press `s` in `/workflows` to save it as a project command.

**Part B: a mechanical change with `/batch`.**

1. Pick a real, boring change across many files. For example:

   ```text
   /batch replace every console.log call under src/ with the logger from src/lib/logger.ts, using logger.info, and keep behavior identical
   ```

2. Read the plan: how many units, which files in each. Push back if units overlap or are too big, before approving.
3. Approve. Watch with `/tasks`.
4. Review the PRs it opens. Each should be small, with passing tests. Merge them one at a time.

Then write three sentences: did either run beat what a single session would have done, and was it worth the usage (`/usage`)? That's the phase's last exercise.

## Use cases

| Situation | Tool | Why |
| --- | --- | --- |
| Audit every route, query or component for one kind of bug | Workflow, with adversarial verification | Same attention for every file; fewer false alarms |
| Keep fixing type errors until `tsc` passes | Workflow with a stop condition | Loops without your input |
| Cross-checked research with sources | `/deep-research <question>` | Bundled workflow |
| Rename, import change or API migration across 200 files | `/batch` | Worktree per unit, PR per unit |
| JavaScript to TypeScript, folder by folder | `/batch` | Mechanical, splits cleanly |
| A recurring audit you'll run monthly | Save the workflow with `s` | Runs as `/<name>` later |

## Common mistakes

- **First run on the whole codebase.** → A `Large workflow` warning and a big bite out of your limit before you know if it helps. **Fix:** one directory first.
- **Approving without reading the script.** → It may do more (or other) than you meant. **Fix:** **View raw script** until you trust the pattern.
- **Forgetting allow rules for a long run.** → The run pauses on permission prompts while you're away. **Fix:** add allow rules for the tools its agents need ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).
- **Using `/batch` for a change that needs judgment.** → 30 units each make different decisions. **Fix:** `/batch` is for mechanical changes; design changes need one session and a spec.
- **Approving a `/batch` plan with overlapping units.** → PRs that conflict with each other. **Fix:** check the plan; ask Claude to regroup before approving.
- **Merging 30 PRs without review.** → Mechanical isn't the same as correct. **Fix:** review each, or at least sample and rely on tests you trust.

## Senior-engineer tips

- **Verification is the real feature.** A workflow that only fans out is just expensive parallelism. Ask for a verification step ("adversarially verify each finding") to cut false positives.
- **Give it a stop condition.** "Until the type check passes or two rounds make no progress" stops a workflow from looping on a problem it can't solve.
- **Read the script like code review.** It's a program that will spend your quota. Check the scope, the verification and the stop condition.
- **Prefer `/batch` for changes, workflows for findings.** `/batch` gives you reviewable PRs; workflows give you a report you then act on.
- **Save what works.** A saved workflow in `.claude/workflows/` is a team asset, like a skill ([6.2](../../06-extending-claude-code/02-skills/README.md)).
- **When not to use either:** a change in five files, or a question one Explore subagent can answer. The overhead isn't worth it.

## Try it yourself

- [ ] Run one read-only workflow on one folder of your practice project. *(done when: you've read its script, watched it in `/workflows`, and decided on each finding)*
- [ ] Use `/batch` for one mechanical change across many files. *(done when: its PRs are reviewed and merged, the phase checklist item)*
- [ ] Save a workflow that proved useful. *(done when: it runs as `/<name>` in a new session)*
- [ ] Write three sentences comparing the workflow or `/batch` run with a single session, using `/usage` numbers. *(done when: they're in your `NOTES.md`)*

## Check your understanding

1. How does a dynamic workflow differ from Claude using a few subagents?
2. You're on Pro and "use a workflow" does nothing special. Why?
3. What does `/batch` do before it changes anything?
4. When should you use `/batch` instead of a workflow?
5. Which command shows a workflow's phases and lets you pause it?

<details>
<summary>Answers</summary>

1. The plan lives in a script, not in Claude's turn-by-turn reasoning; intermediate results stay in script variables, not Claude's context; and it scales to dozens or hundreds of agents with cross-checking.
2. On Pro, workflows must first be turned on in `/config` (the Dynamic workflows row).
3. It researches the codebase, splits the work into 5–30 independent units and presents a plan for you to approve.
4. For one mechanical change across many files, when you want an isolated worktree and a PR per unit. Workflows suit analysis, audits and verification with a combined result.
5. `/workflows` (`p` pauses or resumes, `x` stops).

</details>

## Quick reference

| Command or setting | Purpose |
| --- | --- |
| "use a workflow to ..." / `ultracode` | Start a dynamic workflow |
| `/effort ultracode` (`off`) | Workflows for every prompt in this session |
| `/deep-research <question>` | Bundled research workflow |
| `/workflows` | Watch, pause (`p`), stop (`x`), save (`s`) runs |
| `.claude/workflows/`, `~/.claude/workflows/` | Saved workflows → `/<name>` |
| `/config` → Dynamic workflows | Turn on (Pro) or off |
| `workflowSizeGuideline`: `small`, `medium`, `large`, `unrestricted` | How big Claude makes workflows |
| `"disableWorkflows": true`, `CLAUDE_CODE_DISABLE_WORKFLOWS=1` | Turn workflows off |
| `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` | Concurrent agents (default up to 16) |
| `/batch <instruction>` | 5–30 worktree units, one PR each |
| `/tasks` | Background work in this session |

## Sources

**Official docs:**

- [Orchestrate subagents at scale with dynamic workflows](https://code.claude.com/docs/en/workflows.md): what a workflow is, availability, starting one, `ultracode`, approval, script shape, `/workflows`, saving, limits, cost and size guideline, turning off
- [Commands](https://code.claude.com/docs/en/commands.md): `/batch`, `/tasks`, `/workflows`
- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): `/batch` as a packaged use of subagents and worktrees

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Agent teams](../05-agent-teams/README.md) · [⬆ Phase 7](../README.md) · [Phase 8: Automation: scripts, schedules, CI and the Agent SDK ➡](../../08-automation/README.md)
