# 7.5 Agent teams

> **Phase 7 · Parallel agents** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~14 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- An **agent team** is several Claude Code sessions working together: a **lead** that spawns and coordinates **teammates**, a shared **task list**, and a **mailbox** so teammates can message each other directly.
- Agent teams are **experimental and off by default**. Turn them on with `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` in the `env` block of `settings.json`. The docs list *"known limitations around session resumption, task coordination, and shutdown behavior."*
- Use a team when workers need to **talk to each other**: reviewers challenging each other, competing debugging hypotheses, front end and back end in step. For focused tasks where only the result matters, subagents are cheaper.
- Teams **don't isolate teammates in worktrees**. Give each teammate **its own set of files**, or they overwrite each other.
- **Cross-session messaging** is the lighter cousin: Claude can send a message to *any* of your other sessions (`Let @api-worker know the migration finished`). It's on by default in recent versions.

## What it is

In plain words: a subagent is a colleague you send off with a question; they come back with an answer. An agent team is a small group in a room: a lead hands out tasks, and the members can talk to each other, not just to the lead.

| Component | Role |
| --- | --- |
| **Team lead** | Your main session. It spawns teammates and coordinates the work |
| **Teammates** | Separate Claude Code instances, each working on assigned tasks |
| **Task list** | A shared list of work items that teammates claim and complete |
| **Mailbox** | The messaging system between agents |

How a team compares with subagents (from the docs):

| | Subagents | Agent teams |
| --- | --- | --- |
| **Context** | Own context window; results return to the caller | Own context window; fully independent |
| **Communication** | Return a result to the caller | Teammates message each other directly |
| **Coordination** | The main agent manages all work | Self-coordination through messages and a shared task list |
| **Best for** | Focused tasks where only the result matters | Complex work requiring discussion and collaboration |
| **Token cost** | Lower: results summarized back | **Higher: each teammate is a separate Claude instance** |

## Why it matters

Some problems need disagreement. A team was chasing a bug where users got disconnected after one message. One session found a plausible cause, fixed it, and declared victory. The bug came back.

Investigating with a team works differently. Five teammates each take one hypothesis (WebSocket timeout, auth token refresh, a proxy setting, a race in reconnect, a client-side error handler) and *try to disprove each other's theories*. The theory that survives the debate is more likely to be right than the first plausible one a single session finds.

Subagents can't do this: they report to the caller, not to each other.

## How it works

```mermaid
flowchart TB
    L[Team lead<br/>your session] -->|spawns, assigns| T1[Teammate: security]
    L --> T2[Teammate: performance]
    L --> T3[Teammate: tests]
    T1 <-->|messages| T2
    T2 <-->|messages| T3
    T1 <-->|messages| T3
    TL[(Shared task list)] --- T1 & T2 & T3
```

### Turning it on

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  }
}
```

Put it in `~/.claude/settings.json` (just for you) or the environment. Two side effects to know:

- Spawning teammates needs an **interactive** session. In `claude -p` and the Agent SDK, Claude doesn't spawn teammates.
- While teams are on, a subagent that Claude gives a **name** launches as a teammate instead of a normal subagent. Set the variable to `"0"` to switch back.

### Starting a team

You ask in plain language. From the docs:

```text
I'm designing a CLI tool that helps developers track TODO comments across
their codebase. Spawn three teammates to explore this from different angles:
one on UX, one on technical architecture, one playing devil's advocate.
```

The lead fills the task list, spawns the teammates and synthesizes what they find. If Claude uses subagents instead, ask again and explicitly request an agent team.

You can name a model: *"Spawn 4 teammates to refactor these modules in parallel. Use Sonnet for each teammate."*

### Giving teammates context

Teammates **don't inherit the lead's conversation**. Each starts with only its spawn prompt. Make the spawn prompt a full brief, as the docs show:

```text
Spawn a security reviewer teammate with the prompt: "Review the authentication
module at src/auth/ for security vulnerabilities. ..."
```

### Splitting files between teammates

This is the most important rule. Teams **don't** put teammates in separate worktrees ([7.3](../03-worktrees/README.md)). Two teammates editing the same file overwrite each other. So:

- Give each teammate an explicit area: "teammate A owns `src/api/`, teammate B owns `src/web/`".
- Prefer read-only work (research, review) when you start out.
- Avoid teams for sequential work or edits to the same file.

### Watching and steering

In the default **in-process** mode, all teammates run in your terminal and appear in a panel:

| Key | Action |
| --- | --- |
| `↑` / `↓` | Select a teammate |
| `Enter` | Open its transcript and message it directly |
| `Esc` | Clear the selection; in a transcript, interrupt that teammate's turn |

**Split panes** give each teammate its own pane, but require tmux or iTerm2 (set `teammateMode` in `~/.claude/settings.json`). In-process works in any terminal.

To stop a teammate, ask the lead: *"Ask the researcher teammate to shut down."* If the lead starts doing the work itself instead of waiting: *"Wait for your teammates to complete their tasks before proceeding."*

**Plan first for risky work:** put the lead in plan mode before spawning, and teammates plan before they implement.

Permission prompts from teammates appear in the lead's session, and a message from another agent can never answer a permission prompt for you.

### Quality gates with hooks

Three hook events ([6.3](../../06-extending-claude-code/03-hooks/README.md)) are made for teams. Exit code 2 in each:

| Event | Fires when | Exit 2 does |
| --- | --- | --- |
| `TeammateIdle` | A teammate is about to go idle | Keeps it working, with your stderr as feedback |
| `TaskCreated` | A task is being created | Rolls back the creation |
| `TaskCompleted` | A task is being marked complete | Prevents completion (for example, until tests pass) |

### Limitations to plan around

From the docs, at the time of writing:

- `/resume` and `/rewind` don't restore in-process teammates.
- Teammates sometimes fail to mark tasks complete, which blocks tasks that depend on them.
- One team per session, no nested teams, and the lead is fixed.

### Cross-session messaging

Agent teams are one way for sessions to talk. **Cross-session messaging** is a simpler, general one: Claude can send a plain-text message from one of your sessions to another, on this machine, another of your machines, or in the cloud. It needs Claude Code v2.1.224 or later (v2.1.234 on native Windows), and is on with nothing to enable.

You don't call anything yourself; you ask:

```text
Ask the session running in my other terminal whether the migration finished
```

```text
Let @api-worker know the schema migration finished
```

Run `/list-agents` (or `/peers`) to see which sessions are reachable. Name sessions with `/rename` or `--name` so they're easy to address. The receiving session shows:

```text
> Message from @api-worker: Schema migration finished (ctrl+o to expand)
```

What a message can't do: it carries **only text**, never the sender's conversation or files. It **can't approve anything**: a message from another session is never your consent, and commands in it, like `/compact`, arrive as plain text. Delivered messages count toward usage like a prompt you type. The `crossSessionInbound` setting (`accept`, `hold` or `refuse`) controls what a session does with incoming messages.

Use it to coordinate sessions you run yourself in worktrees (7.3) or agent view (7.4): *"tell the frontend session the API response shape changed"*.

## Hands-on example

Run one review team on a real PR from your practice project. Reviews are read-only, so there's no risk of teammates overwriting files.

**1. Enable teams** in `~/.claude/settings.json`:

```json
{
  "env": {
    "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"
  }
}
```

**2. Note your usage** before starting (`/usage`), so you can compare later.

**3. Start the team** in your project (the prompt is from the docs; change the PR number):

```text
Spawn three teammates to review PR #142:
- One focused on security implications
- One checking performance impact
- One validating test coverage
Have them each review and report findings.
```

**4. Watch.** Use `↑`/`↓` and `Enter` to open a teammate's transcript. Message one directly: *"Check whether the new export endpoint is rate limited."*

**5. Read the lead's synthesis.** Then run `/usage` again.

**6. Compare.** Run `/code-review` on the same PR in a fresh session ([5.1](../../05-review-prs-and-security/01-local-code-review/README.md)). Write three sentences: did the team find anything the single review missed, and was it worth the extra usage? That's this phase's exercise.

**7. Try messaging** between two sessions you run yourself. In terminal 1: `claude --name api-worker`. In terminal 2:

```text
Let @api-worker know that the Report type now has a timezone field.
```

Watch the message arrive in terminal 1.

## Use cases

| Situation | Team setup | Why a team |
| --- | --- | --- |
| Reviewing a risky PR from several angles | 3 reviewers: security, performance, tests | Read-only; reviewers can challenge each other |
| A bug with several plausible causes | 3–5 teammates, one hypothesis each, told to disprove each other | Debate beats the first plausible answer |
| Exploring a design | UX, architecture, devil's advocate | Different viewpoints in parallel |
| A feature spanning API and UI | 2 teammates with strict file ownership (`src/api/` vs `src/web/`) | They agree on the contract by messaging |
| Two of your own sessions need to sync | Cross-session messaging | No team needed |

## Common mistakes

- **Two teammates on the same file.** → They overwrite each other. **Fix:** state file ownership in the spawn prompt.
- **One-line spawn prompts.** → Teammates don't know the context and guess. **Fix:** give each a full brief: files, goal, output.
- **A team for sequential work.** → Teammates wait on each other or duplicate work. **Fix:** one session, maybe with subagents.
- **Too many teammates.** → Cost grows with each teammate and coordination gets harder. **Fix:** start small; three focused teammates often beat five scattered ones.
- **Forgetting it's experimental.** → A teammate that never marks its task done blocks the rest, and `/resume` won't bring the team back. **Fix:** stay and steer; don't leave long team runs unattended.
- **Expecting a message to approve a prompt.** → It can't, by design. **Fix:** answer permission prompts yourself, in the lead session.

## Senior-engineer tips

- **Start with research and review.** They need no file ownership and show you quickly whether teams help on your codebase.
- **Ask for disagreement on purpose.** The value of a team over subagents is that members can challenge each other. Say so: *"try to disprove each other's theories"*.
- **Gate completion with hooks.** A `TaskCompleted` hook that runs the tests stops a teammate from marking work done when it isn't.
- **Measure against one session.** Teams cost more by design. Keep using them only where your notes show they found things one session missed.
- **Reach for messaging first.** If you only need two sessions to share a fact, cross-session messaging does it without a team.

## Try it yourself

- [ ] Run the three-reviewer team on one PR and compare it with a single `/code-review`. *(done when: you've written three sentences on whether it beat a single session, as the phase checklist asks)*
- [ ] Run a "competing hypotheses" team on a real bug, with teammates told to disprove each other. *(done when: the lead reports which theory survived and why)*
- [ ] Use cross-session messaging between two named sessions. *(done when: a message from one appears in the other)*
- [ ] Add a `TaskCompleted` hook that exits 2 when the tests fail. *(done when: a teammate can't mark a task done with failing tests)*

## Check your understanding

1. How do you turn agent teams on?
2. What's the main difference between a team and a set of subagents?
3. Why must you split files between teammates?
4. Do teammates see the lead's conversation?
5. Can a message from another session answer a permission prompt?

<details>
<summary>Answers</summary>

1. Set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `1` in the `env` block of `settings.json` or in your environment.
2. Teammates message each other directly and share a task list. Subagents only return results to the caller. Teams also cost more: each teammate is a separate Claude instance.
3. Teams don't isolate teammates in worktrees, so two teammates editing the same file overwrite each other.
4. No. Each starts with only its spawn prompt, so give it a full brief.
5. No. A message is never your consent; you answer permission prompts yourself.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `"env": { "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1" }` | Turn agent teams on (experimental) |
| "Spawn N teammates to ..." | Start a team (plain-language prompt) |
| `↑` / `↓`, `Enter`, `Esc` | Select a teammate, open and message it, interrupt |
| `teammateMode` | In-process or split panes (tmux / iTerm2) |
| "Ask the <name> teammate to shut down" | Stop a teammate |
| `TeammateIdle`, `TaskCreated`, `TaskCompleted` | Hook events for team quality gates |
| "Let @<session> know ..." | Cross-session message |
| `/list-agents` (or `/peers`) | Reachable sessions |
| `/rename`, `claude --name <name>` | Name a session so it's easy to address |
| `crossSessionInbound`: `accept` / `hold` / `refuse` | Control incoming messages |

## Sources

**Official docs:**

- [Orchestrate teams of Claude Code sessions](https://code.claude.com/docs/en/agent-teams.md): experimental status and enabling, architecture, comparison with subagents, starting a team, models, context, display modes, controlling teammates, hooks, use-case prompts, best practices, limitations
- [Message your other Claude Code sessions](https://code.claude.com/docs/en/cross-session-messaging.md): requirements, sending, `/list-agents`, how incoming messages are treated, `crossSessionInbound`
- [Hooks reference](https://code.claude.com/docs/en/hooks.md): `TeammateIdle`, `TaskCreated`, `TaskCompleted`
- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): file isolation for teams

**Video companion (Udemy):** 105, 106

---

[⬅ Agent view](../04-agent-view/README.md) · [⬆ Phase 7](../README.md) · [Dynamic workflows and /batch ➡](../06-workflows-and-batch/README.md)
