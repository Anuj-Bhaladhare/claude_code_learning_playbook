# 7.4 Agent view

> **Phase 7 · Parallel agents** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~12 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Agent view** (`claude agents`) is one screen for all your **background sessions**: what's working, what needs your input, what's done. It's a **research preview** at the time of writing, so keys and layout may change.
- Type a prompt and press `Enter` to **dispatch** a new background session. Each prompt starts its *own* session. From the shell, `claude --bg "<prompt>"` does the same.
- `Space` **peeks** at a session and lets you reply; `Enter` or `→` **attaches** to the full conversation; `←` on an empty prompt **detaches**. Detaching never stops a session.
- Background sessions keep running with no terminal open. Before editing files, each one **moves into its own worktree**, and when done it commits, pushes and may open a **draft PR**. It never pushes to `main` or `master`, force-pushes or merges.
- *"Each session uses your subscription quota independently."* Five sessions draw on your limit five ways at once.

## What it is

In plain words: so far, every Claude session you've run needed its own terminal and your attention. Agent view lets you hand off a task, close the terminal, and come back later, like assigning a ticket and checking the board.

The docs: *"Agent view, opened with `claude agents`, is one screen for all your background sessions: what's running, what needs your input, and what's done. Dispatch new sessions, watch their state at a glance instead of scrolling through transcripts, and step in only when one needs you."*

Terms:

- **Background session:** a full Claude Code conversation that runs without a terminal attached. A separate **supervisor** process keeps it going.
- **Dispatch:** start a new background session with a prompt.
- **Peek:** see a session's latest output or question without opening it.
- **Attach / detach:** open the full conversation in your terminal / go back to the list.

How it differs from the other approaches ([7.1](../01-choosing-a-parallel-approach/README.md)): with subagents, *Claude* coordinates inside one conversation. With agent view, *you* coordinate. Sessions report only to you, unless Claude relays between them with cross-session messaging ([7.5](../05-agent-teams/README.md)).

## Why it matters

A developer had four small tasks on a Friday afternoon: investigate a flaky test, update a dependency, write docs for an endpoint, and fix a lint warning across the codebase. Done one by one in a single terminal, each one waits for the previous. Done in four terminals, they spent the afternoon switching windows and lost track of which one was waiting for a permission answer.

In agent view, they dispatched four prompts in two minutes. The list showed which session was **working**, which **needs input** (yellow), and which was **completed** (green). They answered the one question that came up through the peek panel, reviewed three draft PRs, and never opened a second terminal.

## How it works

```mermaid
flowchart LR
    Y[You] -->|type a prompt, Enter| AV[claude agents]
    AV --> S1[Session 1<br/>working]
    AV --> S2[Session 2<br/>needs input]
    AV --> S3[Session 3<br/>completed]
    S1 & S2 & S3 --> SUP[Supervisor process<br/>runs them without a terminal]
    S3 --> PR[Branch pushed,<br/>draft PR #N]
```

### Opening and dispatching

```bash
claude agents
```

Type a task at the bottom and press `Enter`. A new session starts on it and appears as a row. *"Every prompt you enter here starts its own new session"*: a second prompt launches a second session, not a follow-up.

Useful prefixes in the dispatch box:

| Prefix | Effect |
| --- | --- |
| `<agent-name> <prompt>` | If the first word is one of your custom subagents ([7.2](../02-custom-subagents/README.md)), that agent runs the session |
| `@<agent-name>` | Run that subagent, anywhere in the prompt |
| `@<repo>` | Run the session in that repository |
| `! <command>` | Run a shell command as a background job instead of a Claude session |

New sessions run in the directory you opened agent view from. To scope the list to one project: `claude agents --cwd ~/projects/my-app`.

**To move an existing session into the background**, run `/bg` (or `/background`) inside it, or press `←` on an empty prompt. To *copy* the current session into a new background session while you keep working, run `/fork [prompt]`.

### Reading the list

| State | Colour | Meaning |
| --- | --- | --- |
| Working | Animated | Running tools or generating |
| **Needs input** | **Yellow** | Waiting on an answer, a permission decision, or a sandbox or MCP prompt |
| Idle | Dimmed | Ready for your next prompt |
| Completed | Green | Finished successfully |
| Failed | Red | Ended with an error |
| Stopped | Grey | You stopped it, or its process ended |

Each row has a one-line summary written by a small Haiku-class model (a short extra request per turn, billed like the session). When a session opens a PR, a `#1234` label appears, coloured by its check and review status (yellow waiting or failing, green passing, purple merged).

While agent view is open, you also get a **notification** when a session needs input, finishes or fails. It fires the `Notification` hook with `agent_needs_input` or `agent_completed` ([6.3](../../06-extending-claude-code/03-hooks/README.md)).

### Peek, reply, attach

| Key | Action |
| --- | --- |
| `↑` / `↓` | Move between rows |
| `Space` | Open or close the **peek** panel (latest output, or the question it's waiting on) |
| type + `Enter` in peek | **Reply** without leaving the list (`!` prefix sends a shell command) |
| `Enter` or `→` | **Attach** to the full conversation (Claude posts a recap of what happened) |
| `←` on an empty prompt, or `/exit` | **Detach** back to the list |
| `Ctrl+R` | Rename the session |
| `Ctrl+T` | Pin it to the top |
| `Ctrl+X` | Stop it; `Ctrl+X` again within two seconds deletes it from the list |
| `?` | Show all shortcuts |

Two details:

- **Permission prompts aren't answered by a peek reply.** Attach (`→` with an empty reply box) to answer the dialog.
- A peek reply of exactly `/stop` stops the session at once.

Filter the list by typing in the dispatch box: `s:blocked` (everything waiting on you), `a:<agent>`, `n:<text>` (name contains), `#1234` (the session working on that PR).

### Where file edits go

*"Before editing files, Claude moves the session into an isolated git worktree under `.claude/worktrees/`, so parallel sessions can read the same checkout but each writes to its own."* ([7.3](../03-worktrees/README.md))

When a background session has made changes in its worktree, Claude is instructed to preserve the work:

- **Commit and push:** commits without asking; pushes the branch when there's a remote.
- **Draft pull request:** opens one when the task calls for it.
- **Never:** pushes to `main` or `master`, force-pushes or merges.
- **Your instructions win:** if the task, `CLAUDE.md` or memory says you handle commits yourself, Claude leaves git to you.

It skips the worktree when you backgrounded an already-open session (it keeps editing where it was), when it's already in a worktree, or outside a git repository without a `WorktreeCreate` hook. To turn isolation off for a repo, set `"worktree": { "bgIsolation": "none" }` in `.claude/settings.json`.

Every job ends with a report of what was done and where: a path, a branch, a PR or the answer.

### From the shell

```bash
claude --bg "investigate the flaky SettingsChangeDetector test"
claude --bg --name "flaky-test-fix" "investigate the flaky SettingsChangeDetector test"
claude --agent code-reviewer --bg "address review comments on PR 1234"
```

```text
backgrounded · 7c5dcf5d · flaky-test-fix
  claude agents             list sessions
  claude attach 7c5dcf5d    open in this terminal
  claude logs 7c5dcf5d      show recent output
  claude stop 7c5dcf5d      stop this session
```

The prompt is a positional argument; `--bg` with `-p` is rejected.

| Command | Purpose |
| --- | --- |
| `claude agents` | Open agent view |
| `claude agents --json` | Print sessions as JSON (for scripts; don't parse `~/.claude/jobs/`) |
| `claude attach <id\|name>` | Attach in this terminal |
| `claude logs <id\|name>` | Recent output |
| `claude stop <id>` | Stop a session |
| `claude respawn <id>` | Restart a session |
| `claude rm <id>` | Remove it from the list (and its worktree, when safe). The transcript stays available via `claude --resume` |

### Lifetime and cost

- Sessions survive closing agent view, closing your shell, sleep and auto-updates. **Shutting down your machine stops them.**
- *"Each session uses your subscription quota independently, so see Limitations before dispatching many at once."*
- Deleting a session in agent view can remove its worktree too, so make sure the work is committed and pushed first.

## Hands-on example

Hand off three small, independent tasks on your practice project.

**1. Open agent view** in the project:

```bash
claude agents
```

Accept the trust dialog if it appears.

**2. Dispatch three sessions**, pressing `Enter` after each:

```text
Find why the test "exports report as CSV" is flaky. Run it 10 times, report the cause, don't change code.
```

```text
Add JSDoc comments to every exported function in src/utils/. Open a draft PR.
```

```text
spec-reviewer Check the files in src/reports/ against SPEC.md.
```

The third uses your custom `spec-reviewer` agent from 7.2 as the session's main agent. It has only read tools, so it's told which files to check rather than asked to find a diff.

**3. Watch the list.** Rows move from **Working** to **Needs input** or **Completed**. If one turns yellow, select it and press `Space` to see the question. Reply in the peek panel, or press `→` to attach if it's a permission prompt.

**4. Attach to the docs session** when it's done (`Enter`). Read the recap, check the `#N` PR label, then press `←` to detach.

**5. Close everything.** Press `Esc` to leave agent view. Run:

```bash
claude agents --json
```

You'll see the sessions still listed: they don't depend on agent view being open.

**6. Clean up.** Merge or close the PR. In agent view, `Ctrl+X` twice on each finished row to delete it.

## Use cases

| Situation | Why agent view fits |
| --- | --- |
| Several small independent tasks | Dispatch all, answer questions as they come |
| A long investigation (flaky test, slow query) | Runs without a terminal; check back later |
| Running a custom agent on a task | `<agent-name> <prompt>` or `claude --agent <name> --bg` |
| Moving a long session out of the way | `/bg` or `←`, then keep working elsewhere |
| Scripting a nightly check from cron | `claude --bg "<prompt>"` plus `claude agents --json` |
| Trying an alternative approach without losing your session | `/fork <prompt>` |

## Common mistakes

- **Typing a follow-up in the dispatch box.** → It starts a *new* session. **Fix:** select the row, `Space`, and reply in the peek panel.
- **Replying to a permission prompt in peek.** → The reply doesn't answer it. **Fix:** attach with `→` and answer the dialog.
- **Dispatching tasks that edit the same files.** → Each has its own worktree, so you get conflicting branches to merge. **Fix:** dispatch only independent work.
- **Deleting a session before pushing its work.** → The worktree can go with it. **Fix:** check the row's PR label or branch first.
- **Dispatching ten sessions on a Pro plan.** → Each uses quota independently; your limit goes fast. **Fix:** dispatch what you can review today.
- **Shutting down the laptop with sessions running.** → They stop. **Fix:** let them finish, or restart them later (`claude respawn`).

## Senior-engineer tips

- **Write dispatch prompts like tickets.** A background session can't ask you clarifying questions in real time without waiting. State the goal, the scope, the check ("run the tests") and the output ("open a draft PR" or "report, don't change code").
- **Say where the work should end.** "Report only" vs "open a draft PR" decides whether you get a branch to review. Be explicit.
- **Protect `main` anyway.** Background sessions are told never to push to `main`, but branch protection is your real guarantee ([5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)).
- **Package recurring tasks as skills.** The docs suggest it: a skill lets you dispatch the same workflow repeatedly without retyping the prompt.
- **Research preview means "check the docs".** Shortcuts may change. If a key doesn't work, press `?`.

## Try it yourself

- [ ] Dispatch three independent tasks from agent view and handle one "needs input" through the peek panel. *(done when: all three are completed and you never opened a second terminal)*
- [ ] Start one session from the shell with `claude --bg --name <name> "<prompt>"`, then `claude logs <name>` and `claude attach <name>`. *(done when: you've seen its output both ways)*
- [ ] Run one of your custom subagents as a background session. *(done when: its row shows it ran as that agent)*
- [ ] Use `/fork` once to try an alternative approach while your main session continues. *(done when: you compared both results and kept one)*

## Check your understanding

1. You type a second prompt in agent view's input box. What happens?
2. A row is yellow. What does that mean, and how do you see why?
3. Does detaching from a session stop it?
4. A background session finished changing code. Where are its changes, and what has Claude done with them?
5. Why should you think twice before dispatching ten sessions?

<details>
<summary>Answers</summary>

1. A second, separate background session starts. Follow-ups go through the peek panel or by attaching.
2. **Needs input**: it's waiting on an answer, a permission decision or a sandbox or MCP prompt. Select it and press `Space` to peek.
3. No. Detaching never stops a background session.
4. In its own worktree under `.claude/worktrees/`. Claude committed, pushed the branch if there's a remote, and may have opened a draft PR. It never pushes to `main`/`master`, force-pushes or merges.
5. Each session uses your subscription quota independently, and you have to review every result.

</details>

## Quick reference

| Command or key | Purpose |
| --- | --- |
| `claude agents` | Open agent view (research preview) |
| `claude agents --cwd <path>` | Only sessions from one project |
| `claude --bg [--name <n>] "<prompt>"` | Dispatch from the shell |
| `claude --agent <name> --bg "<prompt>"` | Dispatch with a custom agent |
| `/bg`, `/background`, `←` (empty prompt) | Send the current session to the background |
| `/fork [prompt]` | Copy the session into a new background session |
| `Space` / `Enter` or `→` / `←` | Peek / attach / detach |
| `Ctrl+X` (twice to delete), `Ctrl+R`, `Ctrl+T` | Stop, rename, pin |
| `s:blocked`, `a:<agent>`, `n:<text>`, `#1234` | Filter the list |
| `claude attach` / `logs` / `stop` / `respawn` / `rm <id>` | Manage from the shell |
| `claude agents --json` | Machine-readable session list |
| `"worktree": { "bgIsolation": "none" }` | Turn off worktree isolation for background sessions |

## Sources

**Official docs:**

- [Manage multiple agents with agent view](https://code.claude.com/docs/en/agent-view.md): quick start, dispatching, states, notifications, peek and reply, attach and detach, keyboard shortcuts, filters, `/fork`, file-edit isolation, shell dispatch and management commands, cost note
- [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees.md): background-session isolation and `worktree.bgIsolation`
- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): how agent view compares

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Parallel sessions with worktrees](../03-worktrees/README.md) · [⬆ Phase 7](../README.md) · [Agent teams ➡](../05-agent-teams/README.md)
