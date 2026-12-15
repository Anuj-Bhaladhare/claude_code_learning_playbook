# 7.2 Custom subagents

> **Phase 7 · Parallel agents** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~16 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **subagent** is a worker Claude starts inside your session. It has its **own context window**, its own system prompt and its own tools, and it returns **only a summary**. Built-in ones include **Explore**, **Plan** and **general-purpose**.
- Define your own as a markdown file in `.claude/agents/` (project) or `~/.claude/agents/` (personal). Only `name` and `description` are required. Claude delegates based on the `description`; you can also force it with `@"name (agent)"`.
- **`tools`** is an allowlist the harness enforces. `tools: Read, Grep, Glob` makes a **read-only** reviewer. Add `Bash` and it can change files again. **`model`** picks the model: `haiku` for simple jobs, `inherit` to match your session.
- A **fork** is a subagent that inherits your **whole conversation**. Start one with `/subtask <task>`. It shares your prompt cache, so it's cheaper than a fresh subagent for tasks that need the same context.
- Subagents run **in the background by default** and count against **the same usage limits** as your session. They're for context isolation, focus and restricted tools, not for smarter answers.

## What it is

In plain words: a subagent is like asking a colleague to "go look into this and tell me what you find". They do the digging in their own notebook and come back with a short answer. Your notebook stays clean.

The docs: *"Use one when a side task would flood your main conversation with search results, logs, or file contents you won't reference again: the subagent does that work in its own context and returns only the summary. Define a custom subagent when you keep spawning the same kind of worker with the same instructions."*

You've already seen subagents at work: Claude uses **Explore** to search codebases, `/code-review` runs a reviewer in a fresh context ([5.1](../../05-review-prs-and-security/01-local-code-review/README.md)), and skills can fork into one with `context: fork` ([6.2](../../06-extending-claude-code/02-skills/README.md)).

Terms:

- **Delegation:** Claude handing a task to a subagent through its `Agent` tool.
- **System prompt:** the subagent's standing instructions: the markdown body of its file. A subagent gets this *instead of* Claude Code's own system prompt.
- **Fork:** a subagent that starts with a copy of your conversation instead of a blank context.

## Why it matters

The docs list five benefits: *"Preserve context... Enforce constraints... Reuse configurations... Specialize behavior... Control costs by routing tasks to faster, lower-cost models like Haiku."*

The two that matter most for a senior workflow:

**A reviewer that can't touch the code.** After a long session building a feature, you ask Claude to "review your own work". It has every assumption it made still in context, so it tends to agree with itself. And if it "fixes" something during review, the change skips your own review. A custom `spec-reviewer` with `tools: Read, Grep, Glob` starts fresh, judges against `SPEC.md` only, and *can't* edit: the harness enforces it.

**Test output that doesn't drown you.** Running a 400-test suite in the main session pours hundreds of lines into your context. A `test-runner` subagent on Haiku runs it and returns five lines: what failed and where.

## How it works

### The built-in subagents

| Agent | Tools | Purpose |
| --- | --- | --- |
| **Explore** | Read-only plus Bash and MCP (no Edit, Write) | Fast codebase search. Claude picks a thoroughness: quick, medium or very thorough |
| **Plan** | Read-only plus Bash and MCP | Designing an implementation in plan mode |
| **general-purpose** | All tools available to subagents | Complex multi-step tasks that need to explore *and* act |

Explore and Plan start **without** your `CLAUDE.md` and git status, to stay fast and cheap. Other built-ins (`statusline-setup`, `claude-code-guide`, `web-fetch`) are used for specific jobs.

### Where definitions live

| Location | Scope | Priority |
| --- | --- | --- |
| Managed settings | Organization | 1 (highest) |
| `--agents '<json>'` flag | This session | 2 |
| `.claude/agents/` | This project (commit it) | 3 |
| `~/.claude/agents/` | All your projects | 4 |
| A plugin's `agents/` | Where the plugin is enabled | 5 |

When two share a name, the higher priority wins. Note this is the **opposite of skills**: for subagents, the project's beats your personal one ([6.1](../../06-extending-claude-code/01-choosing-an-extension/README.md)).

Claude Code **watches** these folders, so a new or edited agent is used on the next delegation with no restart. `/agents` now just prints a reminder: ask Claude to create an agent, or edit the files yourself.

### The file

```markdown
---
name: code-improver
description: Scans files and suggests improvements for readability, performance, and best practices. Use after writing or modifying code.
tools: Read, Grep, Glob
model: sonnet
---

You are a code improvement specialist. For each issue you find, explain
the problem, show the current code, and provide an improved version.
```

The frontmatter fields you'll use most (all except `name` and `description` are optional):

| Field | What it does |
| --- | --- |
| `name` | Unique ID, such as `spec-reviewer`. The filename doesn't need to match. |
| `description` | **When** Claude should delegate. Add "use proactively" to encourage automatic use. |
| `tools` | Allowlist. Omit it and the subagent inherits every tool available to subagents. |
| `disallowedTools` | Tools to remove, such as `Write, Edit`. Applied before `tools`. |
| `model` | `sonnet`, `opus`, `haiku`, `fable`, a full model ID, or `inherit`. |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions` or `plan`. Ignored if your session is in bypass, accept-edits or auto mode. |
| `maxTurns` | Stop after this many turns; output is marked partial and can be resumed. |
| `skills` | Skills whose **full content** is preloaded at start ([6.2](../../06-extending-claude-code/02-skills/README.md)). |
| `mcpServers` | Extra MCP servers, by name or inline ([6.4](../../06-extending-claude-code/04-mcp/README.md)). |
| `hooks` | Hooks that apply only while this subagent runs ([6.3](../../06-extending-claude-code/03-hooks/README.md)). |
| `memory` | `user`, `project` or `local`: a memory folder the agent keeps across sessions. |
| `isolation` | `worktree`: run in a temporary git worktree ([7.3](../03-worktrees/README.md)). |
| `background` | `true` keeps it in the background even when Claude asks to wait. |
| `effort`, `color`, `omitClaudeMd` | Effort level; display colour; start without `CLAUDE.md`. |

Unknown fields are **ignored without an error**, and multi-word fields are camelCase (`disallowedTools`, not `disallowed-tools`). A typo silently does nothing. Check files with `claude plugin validate .claude/agents`.

### Limiting tools: what "read-only" really means

`tools` is enforced by the harness, not requested in a prompt. Three patterns:

| You write | The subagent can | Truly read-only? |
| --- | --- | --- |
| `tools: Read, Grep, Glob` | Read and search only | **Yes** |
| `tools: Read, Grep, Glob, Bash` | Read, search, run commands | **No**: the docs warn *"The subagent can still change files through Bash."* |
| `disallowedTools: Write, Edit` | Everything except those two | **No**: Bash is still there |

A `disallowedTools` entry like `Bash(git push *)` removes **all** of `Bash`, not just that command. To block specific commands, use a `permissions.deny` rule instead ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)).

Subagents also inherit your **permission rules**: a deny rule in settings applies to them too.

### Choosing a model

Order of precedence: a model Claude passes when it starts the subagent → the `model` field → `CLAUDE_CODE_SUBAGENT_MODEL` → your session's model.

| Job | Model | Why |
| --- | --- | --- |
| Run tests, summarize logs, search | `haiku` | Simple, cheap, fast |
| Review against a spec, write tests | `sonnet` or `inherit` | Needs judgment |
| Hard design or debugging | `opus` or `inherit` | Worth the cost |

`/tasks` names the model on each subagent's row, so you can check.

### How Claude uses them

- **Automatically**, by matching your request to each `description`. Descriptions load into context every session, so keep them short. Claude Code warns when your custom agents' descriptions pass 15,000 tokens in total.
- **By name in a prompt**: `Use the test-runner subagent to fix failing tests`. Claude still decides.
- **By @-mention**: `@"spec-reviewer (agent)" check the export feature`. This makes Claude run that subagent for the task.
- **As the whole session**: `claude --agent spec-reviewer` runs the session *as* that agent, with its prompt replacing Claude Code's own.

### Background by default

With nothing configured, a subagent Claude starts from your main conversation runs **in the background**. You keep working; its result arrives as a notification in a later turn. If it needs a permission, the prompt appears in your session naming the subagent. Approve, or press `Esc` to deny that one call without stopping it.

Check on subagents with `/tasks`, or type `@` and the first letter of a named subagent.

### Forks

A fork is a subagent that inherits *"the entire conversation so far instead of starting fresh"*.

| | Fork | Normal subagent |
| --- | --- | --- |
| Context | Your full conversation | Only the prompt it's given |
| System prompt, tools, model | Same as yours | From its definition |
| Prompt cache | **Shared with yours** | Separate |

Start one yourself:

```text
/subtask draft unit tests for the parser changes so far
```

It appears in a panel under your prompt and runs in the background. Its tool calls stay out of your conversation; only its final result comes back. Claude can also start forks on its own (fork mode is on by default).

Use a fork when a fresh subagent *"would need too much background to be useful"*, or to try several approaches from the same starting point. Don't confuse it with `/fork`, which copies your session into a separate **background session** ([7.4](../04-agent-view/README.md)).

### Resuming, nesting and limits

- Each delegation creates a **new** instance. To continue one, ask Claude to resume it: *"Continue that code review and now analyze the authorization logic."* It keeps its full history.
- Subagents can start subagents, up to **three layers** deep by default (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; `1` turns nesting off).
- At least **20** can run at once (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`).
- Subagent transcripts are deleted after `cleanupPeriodDays` (30 by default).

## Hands-on example

You'll add two subagents to your practice project. They're in [examples/agents/](examples/agents/):

| Agent | Tools | Model | Job |
| --- | --- | --- | --- |
| [spec-reviewer](examples/agents/spec-reviewer.md) | `Read, Grep, Glob` | `sonnet` | Checks a change against `SPEC.md`; read-only, enforced |
| [test-runner](examples/agents/test-runner.md) | `Bash, Read, Grep, Glob` | `haiku` | Runs tests, returns only failures |

**1. Install and validate:**

```bash
mkdir -p .claude/agents
cp <playbook>/07-parallel-agents/02-custom-subagents/examples/agents/*.md .claude/agents/
claude plugin validate .claude/agents
```

```text
✔ Validation passed
```

**2. Review a feature against its spec.** Take a feature you built with a `SPEC.md` in Phase 4. On its branch, start `claude` and type:

```text
@"spec-reviewer (agent)" Review the CSV export change against SPEC.md.
The changed files are the ones in `git diff --name-only main`.
```

Claude works out the changed files and hands them to the reviewer. A row like `spec-reviewer(Review CSV export against spec)` appears. Because the reviewer has no `Bash`, the main session does the `git diff`; the reviewer only reads. You get back a short report in the agent's format: **Missing**, **Partly met**, **Untested**, **Verdict**.

**3. Prove it's read-only.** Ask:

```text
@"spec-reviewer (agent)" Add the missing test for the first "Untested" item
in the report above, in the export test file.
```

Each @-mention starts a new instance, so Claude passes the reviewer the item from the report. The reviewer still can't add the test: it has no `Edit`, `Write` or `Bash`. It should say it can only report. That's the harness enforcing `tools`, not the model being polite.

**4. Run tests without the noise:**

```text
Use the test-runner subagent to run the tests.
```

Run `/context` before and after. Your main context grows by a few lines (the summary), not by the full test output. `/tasks` shows the subagent ran on Haiku.

**5. Try a fork.** After discussing a design for a while:

```text
/subtask write the migration for the schema we just agreed on, but don't run it
```

The fork knows everything you discussed, without you re-explaining it.

## Use cases

| Situation | Subagent | Key settings |
| --- | --- | --- |
| Independent review against a spec | `spec-reviewer` | `tools: Read, Grep, Glob` |
| Running tests, linters or builds with long output | `test-runner` | `model: haiku` |
| Searching an unfamiliar codebase | Built-in **Explore** | — |
| A database helper that must never write | `db-reader` with `tools: Bash` and a `PreToolUse` hook that rejects writes (the docs' example), plus a read-only DB user | `hooks` |
| A specialist that should know your API style | `api-developer` | `skills: [api-conventions]` |
| A side task needing everything you've discussed | Fork with `/subtask` | — |
| Mechanical edits that might collide | `refactorer` | `isolation: worktree` |

## Common mistakes

- **Calling an agent with `Bash` "read-only".** → It can still `sed -i` or `rm`. **Fix:** remove `Bash` for real read-only; otherwise say "review-only by instruction".
- **A vague `description`** ("helps with code"). → Claude delegates to it for everything, or never. **Fix:** say what it does and when: "Use after implementing a feature from a spec".
- **Typo in a field name** (`disallowed-tools`, `Model`). → Silently ignored. **Fix:** exact camelCase; run `claude plugin validate .claude/agents`.
- **Giving a fresh subagent a one-line task that needs history.** → It lacks context and guesses. **Fix:** write a full brief, or use a fork.
- **Delegating tiny tasks.** → Each subagent has startup cost and its own requests. **Fix:** delegate when the work is self-contained and produces output you don't need to keep.
- **Expecting a personal agent to override the project's.** → For subagents, project wins. **Fix:** use a different name.

## Senior-engineer tips

- **Restrict tools by default.** Start every custom agent with the minimum tools and add more only when it fails without them. The tool list is the only part the harness enforces; everything in the prompt is a request.
- **Make reviewers independent.** A reviewer that shares your conversation shares your blind spots. A fresh subagent with a narrow brief ("correctness against SPEC.md, skip style") finds different problems.
- **Write the output format into the agent.** A fixed shape ("Missing / Partly met / Verdict") makes results comparable across runs and easy to scan.
- **Haiku for mechanical, your main model for judgment.** Routing test runs and log triage to Haiku saves real money over a week.
- **When not to use one:** the docs suggest staying in the main conversation for *"frequent back-and-forth or iterative refinement"*, quick targeted changes, or when latency matters. For a quick question about what's already in context, `/btw` is cheaper.
- **Commit `.claude/agents/`.** A team that shares the same reviewer gets the same review standard.

## Try it yourself

- [ ] Install `spec-reviewer` and use it on one of your Phase 4 PRs against its `SPEC.md`. *(done when: you have its report and have decided on each gap, the syllabus exercise for this phase)*
- [ ] Prove the reviewer is read-only by asking it to fix something. *(done when: it refuses because it lacks the tools, not just because the prompt says so)*
- [ ] Build one subagent of your own for a job you repeat, with the smallest tool list that works and a `model` chosen on purpose. *(done when: Claude delegates to it automatically from a natural request)*
- [ ] Use `/subtask` once during a long design discussion. *(done when: the fork produced something using context you never re-explained)*

## Check your understanding

1. What's the difference between `tools: Read, Grep, Glob` and `disallowedTools: Write, Edit`?
2. Both `~/.claude/agents/reviewer.md` and `.claude/agents/reviewer.md` exist. Which one runs?
3. When is a fork cheaper than a normal subagent?
4. Your subagent's `Disallowed-Tools: Bash` line has no effect. Why?
5. Name two jobs where you should *not* use a subagent.

<details>
<summary>Answers</summary>

1. The first allows only those three tools: truly read-only. The second removes two tools but keeps `Bash`, which can still change files.
2. The project one. For subagents, `.claude/agents/` (priority 3) beats `~/.claude/agents/` (priority 4).
3. When the task needs the same context you already have: the fork shares your prompt cache, so its first request reuses it.
4. Field names are exact and camelCase: `disallowedTools`. Unknown fields are ignored without an error.
5. Iterative back-and-forth work, quick targeted changes, latency-sensitive tasks, or a question about something already in context (use `/btw`).

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `.claude/agents/<name>.md` | Project subagent (commit it) |
| `~/.claude/agents/<name>.md` | Personal subagent |
| `name`, `description` | Required fields |
| `tools: Read, Grep, Glob` | Enforced read-only |
| `disallowedTools`, `model`, `permissionMode`, `maxTurns` | Restrict, choose model, mode, turn limit |
| `skills`, `mcpServers`, `hooks`, `memory`, `isolation: worktree` | Preload skills, extra MCP, scoped hooks, memory, worktree |
| `@"name (agent)" <task>` | Run a specific subagent |
| `claude --agent <name>` | Run the whole session as that agent |
| `/subtask <task>` | Start a fork |
| `/tasks` | See running and finished subagents (and their models) |
| `claude plugin validate .claude/agents` | Check agent files |
| `CLAUDE_CODE_SUBAGENT_MODEL` | Default model for subagents |
| `"deny": ["Agent(Explore)"]` | Turn off a specific subagent |

## Sources

**Official docs:**

- [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md): built-in subagents, quickstart, locations and priority, frontmatter reference, tools, models, permission modes, delegation and @-mentions, foreground and background, forks, resuming, nesting and limits, best practices and examples
- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): forks vs `/fork`, checking on subagents
- [Commands](https://code.claude.com/docs/en/commands.md): `/agents`, `/fork`, `/btw`

**Video companion (Udemy):** 100–104

---

[⬅ Choosing a parallel approach](../01-choosing-a-parallel-approach/README.md) · [⬆ Phase 7](../README.md) · [Parallel sessions with worktrees ➡](../03-worktrees/README.md)
