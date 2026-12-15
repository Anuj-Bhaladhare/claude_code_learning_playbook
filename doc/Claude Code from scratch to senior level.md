# Claude Code: from scratch to senior level

Dec 15, 2026 @Anuj Kumar

## How to use this syllabus

This is a 12-week plan, at about 8–10 hours a week. It takes you from installing Claude Code to shipping a production-quality product the way a senior engineer would. The official Claude Code documentation at code.claude.com/docs is the backbone: every phase lists the exact docs pages to read, in order. The Udemy course is the video companion for each phase.

**Who it's for:** a full-stack developer with 3–4 years of experience who knows git, APIs, databases and a frontend framework. The plan skips programming basics and teaches you to direct an AI agent the way a senior engineer would: you own the spec, the checks and the review; Claude writes most of the code.

**How each week works**

1. **Read the docs pages listed for the phase, in order.** They are the source of truth, and they change weekly. Each page is also available as plain markdown by adding `.md` to its URL.
2. **Do the exercises** on your own practice project, not only on demos.
3. **Watch the matching Udemy lectures** (listed as "Video companion") for a walkthrough. If a video and the docs disagree, follow the docs.
4. **Tick the checklist** in this doc before moving on.

**How the official docs are organised.** The site has seven areas, and this syllabus walks through most of them in a sensible order:

| Docs area | What it covers | Phases |
| --- | --- | --- |
| Getting started | Overview, quickstart, core concepts, everyday use, platforms, code review and PRs | 0, 1, 4, 5 |
| Build with Claude Code | Agents and parallel work, MCP, skills, hooks, automation, troubleshooting | 6, 7, 8 |
| Plugins | Installing, creating and publishing plugins and marketplaces | 6 |
| Configuration | Settings, permissions, sandboxing, models, interface | 2, 3 |
| Reference | CLI, commands, env vars, tools, hooks reference, checkpointing | All (look things up) |
| Agent SDK | Building your own agents on the Claude Code engine | 8 |
| Administration | Team and enterprise rollout, costs, security | 3, 5 (skim) |

**Two built-in tutors.** Run `/powerup` inside Claude Code for interactive lessons with animated demos. And ask Claude Code questions about itself, such as *"how do I set up hooks?"*: it looks up the answer in the current documentation, so the answer isn't limited to the version you have installed.

**Keep one practice project running the whole time.** Pick something you'd actually use, for example a SaaS-style app with auth, a database, an API and a React frontend. Each phase adds a layer to it, and by week 12 it's your portfolio piece.

## Learning path at a glance

*Diagram: Nine docs-led phases over 12 weeks; the Phase 4 workflow is the turning point (learning path · 9 phases + capstone, 12 weeks)*

Phases 0–3 teach the tool, following the docs' Getting started and Configuration sections. Phases 4–5 teach the engineering discipline. Phases 6–8 extend it with skills, hooks, MCP, parallel agents and automation.

## Phase 0 — How Claude Code works (days 1–3)

Before you touch settings, learn the model of the tool. Almost every bad session comes from not understanding the agentic loop.

**Read, in order**

1. [Overview](https://code.claude.com/docs/en/overview.md): what Claude Code is and where it runs (terminal, IDE, desktop, browser).
2. [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): the agentic loop, tools, what Claude can access, sessions, the context window, checkpoints and permissions.
3. [Best practices](https://code.claude.com/docs/en/best-practices.md): read it once now, and again at the end of Phase 4.
4. [Glossary](https://code.claude.com/docs/en/glossary.md): skim it so the terms in later pages are familiar.

**Key ideas to take away**

- **The agentic loop** has three phases that blend together: gather context, take action, verify results. You can interrupt at any point: `Esc` stops Claude; typing a message and pressing `Enter` queues a correction without stopping it.
- **The harness.** Claude Code is the layer around the model that supplies tools (file operations, search, execution, web, code intelligence) and manages what the model sees.
- **Deterministic vs non-deterministic.** Your prompt, `CLAUDE.md` and skills are read by the model, which usually follows them. Hooks, deny rules and managed settings are enforced by the harness every time. Senior engineers decide which kind each rule needs.
- **The four causes of a bad session:** missing information Claude can't see in the repo; no check to tell it when it's done; a must-never rule written as a prompt instead of enforced; or a default (model, effort, mode) that costs too much for the task.
- **Delegate, don't dictate.** Give the goal, the context and what "done" means. Claude works out which files to read and what to run.

**Video companion (Udemy):** 65–68 (intro, updates, models), 10, 14, 15.

**Exercises**

- [ ] Read the four pages above and write a one-paragraph summary of the agentic loop in your own words.
- [ ] Run `/powerup` and finish the first lessons.
- [ ] Write down three rules for your practice project that must never be broken. You'll enforce them in Phase 6.

## Phase 1 — Install, interfaces and sessions (week 1)

By the end of week 1 you can run Claude Code in the terminal and VS Code, steer a session from the keyboard, and undo anything safely.

**Read, in order**

1. [Quickstart](https://code.claude.com/docs/en/quickstart.md): install, sign in, first change.
2. [Authentication](https://code.claude.com/docs/en/authentication.md): sign in with your Pro account through `/login`. An API key bills separately, so skip it for now.
3. [Use Claude Code in VS Code](https://code.claude.com/docs/en/vs-code.md) and [Use the VS Code extension](https://code.claude.com/docs/en/vs-code-guide.md). If you prefer the app, read [Desktop application](https://code.claude.com/docs/en/desktop.md).
4. [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): keyboard shortcuts, queued messages, background bash, `/btw` side questions.
5. [Commands](https://code.claude.com/docs/en/commands.md): the full slash-command list. Bookmark it.
6. [Manage sessions](https://code.claude.com/docs/en/sessions.md): `--continue`, `--resume`, naming, forking.
7. [Checkpointing](https://code.claude.com/docs/en/checkpointing.md): what `/rewind` restores and what it can't.
8. [Configure your terminal](https://code.claude.com/docs/en/terminal-config.md) and, if setup fails, [Troubleshoot installation and login](https://code.claude.com/docs/en/troubleshoot-install.md).

**Controls to know by heart**

| Action | How |
| --- | --- |
| Stop Claude now | `Esc` |
| Rewind code or conversation | `Esc Esc` or `/rewind` |
| Cycle permission modes | `Shift+Tab` |
| Attach a file or folder | `@path` |
| Run a shell command yourself | `! npm test` |
| Paste a screenshot | `Ctrl+V` (`Alt+V` on Windows) |
| Start fresh / shrink history | `/clear`, `/compact <focus>` |
| Name and resume a session | `/rename auth-fix`, then `claude --resume auth-fix` |
| Copy session into a new branch | `/branch` or `--fork-session` |
| Check setup | `/doctor` |

**Watch out:** checkpoints cover only files Claude edited with its own file tools. They don't undo database changes, deployments or other remote actions, and they work alongside git, not instead of it. Commit often.

**Video companion (Udemy):** 69–72 (setup, desktop, IDE), 73–76 (sessions, commands, modes). Skip 71 (API key) for now.

**Exercises**

- [ ] Install, sign in with Pro, and run `/doctor` until it's clean.
- [ ] Ask Claude for an overview of an existing project, then trace one feature from frontend to database.
- [ ] Make a risky change, then undo it with `/rewind`.
- [ ] Name a session, close the terminal, and resume it by name.

## Phase 2 — Memory and configuration (week 2)

By the end of week 2 your project has a short, useful `CLAUDE.md`, scoped rules, sensible permissions and secrets that Claude can't read.

**Read, in order**

1. [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): `CLAUDE.md` locations and load order, `@` imports, `.claude/rules/` with `paths:`, `AGENTS.md`, auto memory and `/memory`.
2. [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory.md): what lives in `.claude/` and `~/.claude/`.
3. [Settings files and precedence](https://code.claude.com/docs/en/settings.md), then skim [Example settings files](https://code.claude.com/docs/en/settings-example.md).
4. [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md) and [Configure permissions](https://code.claude.com/docs/en/permissions.md).
5. [Bash sandboxing overview](https://code.claude.com/docs/en/sandboxing.md).

**Key ideas**

- **Two kinds of memory.** `CLAUDE.md` is what *you* write: rules and commands. Auto memory is what *Claude* writes as it learns your preferences, stored per repository in `~/.claude/projects/<project>/memory/`. Browse and edit both with `/memory`.
- **Keep `CLAUDE.md` under 200 lines.** Include only what Claude can't learn by reading the code: exact test/typecheck/lint commands, misleading code, team decisions, anything you've corrected twice. Run `/init` to start, then delete most of it. `/doctor` suggests cuts.
- **Scope rules.** Folder-specific rules go in `.claude/rules/*.md` with a `paths:` filter, so they load only when Claude works on matching files. Personal preferences go in `CLAUDE.local.md` (gitignored).
- **Permission modes:** `default` (Manual), `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions`. On current versions, interactive terminal and VS Code sessions start in `auto`, where a background classifier blocks risky actions. `claude -p` runs start in `default`.
- **Deny rules always win.** A rule like `Read(./.env)` in `deny` holds in every mode, including auto and bypass. Add `/sandbox` for OS-level limits on files and network.
- **Scopes.** `~/.claude/settings.json` is yours; `.claude/settings.json` is committed for the team; `.claude/settings.local.json` is yours for this repo; managed settings belong to an organization and can't be overridden.

**Video companion (Udemy):** 77–80 (permission modes, `.claude` directory, folder structure, anatomy of `CLAUDE.md`).

**Exercises**

- [ ] Write a `CLAUDE.md` under 40 lines and confirm it loaded with `/context all`.
- [ ] Add one `.claude/rules/` file scoped to your API folder.
- [ ] Add `Read(./.env)` to `deny`, ask Claude to read `.env`, and watch it get blocked.
- [ ] Open `/memory`, see what auto memory saved after a few sessions, and edit one note.

## Phase 3 — Context, models, effort and cost (week 3)

This week you learn what every request costs and how to keep sessions focused. On a Pro plan, this decides whether you hit your limits by midweek.

**Read, in order**

1. [Explore the context window](https://code.claude.com/docs/en/context-window.md): an interactive simulation of what loads and what each file read costs.
2. [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): why switching models mid-session makes a slow, uncached turn, and what `/compact` costs.
3. [Model configuration](https://code.claude.com/docs/en/model-config.md): models per plan, `/model`, `/effort`, `ultrathink`, auto-compaction thresholds.
4. [Manage costs effectively](https://code.claude.com/docs/en/costs.md): `/usage` and ways to reduce token use.
5. [Output styles](https://code.claude.com/docs/en/output-styles.md): the built-in Concise style and custom styles.

**Key ideas**

- **Running out is rare; paying is not.** Current models have a 1M-token window and compact automatically, but every request re-sends the whole conversation. A session holding three old tasks pays for them on every turn of the fourth.
- **Prompt cache.** On a subscription the cache lasts about an hour, so repeated context is discounted while it's warm and full price once it expires. Switching models mid-session breaks the cache.
- **Effort is the thinking control.** `medium` is the default and fine for everyday work. Use `/effort low` for quick back-and-forth, `high` or `xhigh` for subtle bugs and schema changes, and put `ultrathink` in one prompt for a single hard question. Phrases like "think harder" are just text now.
- **Pick the model per job.** Run `/model` to see what your plan offers. Use Sonnet for routine work and Haiku for simple subagent jobs; save the largest model for hard problems.
- **Habits:** `/clear` between unrelated tasks; `/compact keep the API changes and test commands` instead of a bare `/compact`; add a "Compact Instructions" section to `CLAUDE.md` for what must survive compaction; disconnect MCP servers you aren't using.

**Video companion (Udemy):** 81–84 (Kanban build, context management, context rot, tokens), 119–129 (AI fundamentals). Lecture 83 treats context rot as the main limit; the docs now say focus and cost matter more.

**Exercises**

- [ ] Run `/context` at the start and end of a session and note what grew.
- [ ] Do the same small task at `/effort low` and `/effort high`, and compare quality, time and `/usage`.
- [ ] Keep a one-week usage log (task, model, effort, share of limit) and find your two most expensive habits.

## Phase 4 — The everyday engineering workflow (weeks 4–5)

This is what separates a senior engineer from a vibe coder. Spend two full weeks shipping real features on your practice project with the loop below.

**Read, in order**

1. [Common workflows](https://code.claude.com/docs/en/common-workflows.md): recipes for understanding a codebase, fixing bugs, refactoring, tests, PRs, docs, images, plan mode and subagent research.
2. [Best practices](https://code.claude.com/docs/en/best-practices.md), second read. Focus on "Tell Claude what it can't see", "Give Claude a check to run" and "Steer the session".
3. [Keep Claude working toward a goal](https://code.claude.com/docs/en/goal.md): `/goal`.
4. [Prompt library](https://code.claude.com/docs/en/prompt-library.md): ready prompts to adapt.
5. If your repo is large or a monorepo: [Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases.md).

**The feature loop** (use it for every feature from now on)

1. **Branch.** One feature, one branch, one session.
2. **Spec.** For anything non-trivial: *"Interview me until you could write the spec, then write it to SPEC.md."* Then start a fresh session that builds from it.
3. **Plan.** Switch to plan mode (`Shift+Tab` until the status bar shows plan mode, or `claude --permission-mode plan`). Push back on the plan before any code exists.
4. **Test first.** *"Write a failing test that reproduces this, run it, show me it fails."*
5. **Implement against the check.** *"Make it pass; run the suite and typecheck; show me the output."* For longer runs: `/goal all tests in tests/auth pass and lint is clean`.
6. **Verify the real app.** Run `/verify`, which builds and runs the app and looks at the result. Tests miss UI and integration bugs.
7. **Review and ship.** Covered in Phase 5.

**Prompting habits from the docs**

- Name the file, the symptom and what "fixed" looks like. Hand over evidence (`@file`, screenshots, `cat error.log | claude -p "what's going on here"`) instead of describing it.
- Say *"be ambitious: empty and error states, keyboard navigation"* when you want the full version. Claude otherwise builds the smallest thing that works.
- Always ask for evidence: the command and its output, not "all tests pass".
- Watch the first minute. Press `Esc` when Claude drifts. After two failed corrections, `/clear` and write one better prompt.

**Video companion (Udemy):** 81 (first project), 75 (rewind). The course has no dedicated lectures on this loop.

**Exercises**

- [ ] Ship three features with the full loop, each as its own branch and PR.
- [ ] Fix one real bug test-first: the failing test is committed before the fix.
- [ ] Do one refactor across 5+ files with no behaviour change, proven by the same tests passing before and after.
- [ ] Use `/goal` once on a longer task and read how it decided it was done.

## Phase 5 — Code review, pull requests and security (week 6)

A senior engineer never merges code that only its author has looked at. This week you add independent review, a PR flow and security checks to every change.

**Read, in order**

1. [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local.md): a review of your diff by a fresh subagent that hasn't seen your conversation.
2. [Get a pull request ready with /ship and /steward](https://code.claude.com/docs/en/ship-command.md): open the PR, review it, then "watch" it, fixing failing checks, conflicts and reviewer comments.
3. [Find bugs with ultrareview](https://code.claude.com/docs/en/ultrareview.md): a fleet of bug-hunting agents in the cloud, for bigger or riskier changes.
4. [Catch security issues as Claude writes code](https://code.claude.com/docs/en/security-guidance.md) and [Scan your codebase for vulnerabilities](https://code.claude.com/docs/en/claude-security.md).
5. [Security](https://code.claude.com/docs/en/security.md) and [Data usage](https://code.claude.com/docs/en/data-usage.md): what Claude Code protects and what data it sends.
6. Skim [Code Review](https://code.claude.com/docs/en/code-review.md): the managed, organization-level reviewer, so you know it exists.

**Choose the right review**

| You want | Use |
| --- | --- |
| A quick review of your diff before committing | `/code-review` |
| A review against your spec, correctness only | A prompt: *"use a subagent to review this diff against SPEC.md; report gaps that affect correctness; skip style"* |
| Open the PR, review it, then keep fixing checks and comments | `/ship` |
| Keep an already-open PR healthy without a new review | `/steward` |
| A deep, multi-agent bug hunt on a risky change | `/ultrareview` |
| Security problems flagged while Claude writes | security-guidance plugin |
| A whole-codebase vulnerability scan with patches | Claude Security plugin |

**Rules for `/ship`:** it can commit, push and open the PR as you, so run `git status` first and remove anything you don't want committed. Its watch never merges, approves, force-pushes or turns on auto-merge by itself. You merge.

**Don't drop "skip style".** A reviewer asked to find problems always finds something. Fixing every style nit adds needless abstraction.

**Video companion (Udemy):** no dedicated lectures. Production readiness 132–142 covers related ideas.

**Exercises**

- [ ] Run `/code-review` on each Phase 4 PR and record which findings you accepted and why.
- [ ] Ship one feature end to end with `/ship` and merge it yourself.
- [ ] Run a security scan and fix every high-severity finding with a regression test.

## Phase 6 — Extending Claude Code: skills, hooks, MCP, plugins (weeks 7–8)

By the end of week 8 your project has its own skills, enforced hooks and an MCP connection, packaged as a plugin a teammate could install.

**Read, in order**

1. [Extend Claude Code](https://code.claude.com/docs/en/features-overview.md): the decision guide for `CLAUDE.md`, rules, skills, subagents, hooks, MCP and plugins, including what each costs in context. Read this first.
2. [Extend Claude with skills](https://code.claude.com/docs/en/skills.md): `SKILL.md`, frontmatter, arguments, `context: fork`, bundled skills.
3. [Automate actions with hooks](https://code.claude.com/docs/en/hooks-guide.md), then look things up in the [Hooks reference](https://code.claude.com/docs/en/hooks.md).
4. [Connect to MCP servers](https://code.claude.com/docs/en/mcp-quickstart.md), then [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp.md).
5. [Code intelligence plugins](https://code.claude.com/docs/en/plugins/code-intelligence.md).
6. [Plugins overview](https://code.claude.com/docs/en/plugins/overview.md), [Install and manage plugins](https://code.claude.com/docs/en/plugins/install.md), [Create a plugin](https://code.claude.com/docs/en/plugins/create.md), [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals.md), and [Plugin security and trust](https://code.claude.com/docs/en/plugins/security.md).

**Add each feature when its trigger appears** (from the docs' "build your setup over time" guidance):

| When this happens | Add |
| --- | --- |
| Claude gets a convention or command wrong twice | A line in `CLAUDE.md` |
| You keep typing the same prompt to start a task | A user-invoked skill (`/name`) |
| You paste the same playbook for the third time | A skill |
| You keep copying data from a tool Claude can't see | An MCP server |
| Claude reads many files to find a symbol | A code intelligence plugin |
| A side task floods your conversation with output | A subagent |
| Something must happen every time, without asking | A hook |
| A second repository needs the same setup | A plugin |

**Key ideas**

- **Skills** live in `.claude/skills/<name>/SKILL.md`. Claude sees only the description until it needs the skill. Add `disable-model-invocation: true` for anything with side effects, like a release, so only you can run it. Keep `SKILL.md` under 500 lines and put extra material in supporting files.
- **Hooks** run at lifecycle events such as `PreToolUse`, `PostToolUse`, `Stop`, `SessionStart`, `UserPromptSubmit` and `PreCompact`. Exit code 2 blocks the action and sends stderr back to Claude. `command`, `http` and `mcp_tool` hooks are deterministic; `prompt` and `agent` hooks ask a model to decide.
- **MCP vs CLI.** If a system has a CLI (`gh`, `aws`), Claude can usually just use it. Use MCP for systems without one. MCP tool schemas load on demand, so idle servers cost little context.
- **Pair them.** A hook runs the linter after every edit; a `/fix-lint` skill tells Claude how your team fixes the errors.

**Video companion (Udemy):** 85–89 (skills), 90–94 (hooks), 95–99 (MCP, Tavily), 107–108 (plugins, marketplace).

**Exercises**

- [ ] Write two project skills, one invoked by Claude and one user-only (`disable-model-invocation: true`).
- [ ] Turn your three Phase 0 rules into enforcement: a `PostToolUse` formatter hook, a `PreToolUse` hook that blocks protected paths, and a `Stop` hook that runs the typecheck.
- [ ] Connect one MCP server you'll really use (database, issue tracker or web search) and install a code intelligence plugin.
- [ ] Package your skills and hooks as a plugin, test it with `claude plugin eval`, and install it on a fresh clone.

## Phase 7 — Parallel agents (week 9)

This week you learn to run several streams of work at once without them colliding, and when it's worth the extra usage.

**Read, in order**

1. [Run agents in parallel](https://code.claude.com/docs/en/agents.md): the comparison page. Start here.
2. [Create custom subagents](https://code.claude.com/docs/en/sub-agents.md): `.claude/agents/`, tools, models, forks.
3. [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees.md): `claude --worktree`, `.worktreeinclude`, cleanup.
4. [Manage multiple agents with agent view](https://code.claude.com/docs/en/agent-view.md): `claude agents` (research preview).
5. [Orchestrate teams of Claude Code sessions](https://code.claude.com/docs/en/agent-teams.md) (experimental), [Orchestrate subagents at scale with dynamic workflows](https://code.claude.com/docs/en/workflows.md), and [Message your other Claude Code sessions](https://code.claude.com/docs/en/cross-session-messaging.md).

**Pick the approach by who coordinates the work**

| Approach | Who coordinates | Use it when |
| --- | --- | --- |
| Subagents | Claude, inside one conversation | A side task would flood your session with searches, logs or file contents |
| Agent view (`claude agents`) | You hand off tasks and check back | Several independent tasks running in the background |
| Agent teams (experimental) | A lead session assigns work to teammates who message each other | Claude should split a project and keep the workers in sync |
| Dynamic workflows | A script Claude writes | Work too big for a handful of subagents, or findings you want cross-checked |
| Worktrees | You run each session yourself | Two or three features at once without edit collisions |
| `/batch` | Claude splits one big change into 5–30 worktree units | Large mechanical changes |

**Key ideas**

- Subagents are useful for parallel work, keeping noisy output out of your session, a fresh reviewer, and limiting tools. They don't produce "smarter" answers, and each one costs tokens from the same limit.
- A reviewer subagent with `tools: Read, Grep, Glob` can't edit anything, and the harness enforces that. Set `model: haiku` for simple jobs.
- Agent teams don't isolate teammates in worktrees, so give each teammate its own set of files.
- Check running work with `/tasks` in a session, `claude agents` from the shell, and `/workflows` for workflow runs.

**Video companion (Udemy):** 100–104 (subagents), 105–106 (agent teams), 89 (skill vs subagent).

**Exercises**

- [ ] Build a read-only reviewer subagent and use it on a PR against its `SPEC.md`.
- [ ] Ship two features in parallel worktrees and merge both cleanly.
- [ ] Use `/batch` for one mechanical change across many files.
- [ ] Try one agent-team or dynamic-workflow run and write three sentences on whether it beat a single session.

## Phase 8 — Automation: scripts, schedules, CI and the Agent SDK (week 10)

This week Claude starts working when you aren't there: in scripts, on a schedule, and on GitHub.

**Read, in order**

1. [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md): `claude -p`, output formats, permission flags, `--bare`.
2. [Run prompts on a schedule](https://code.claude.com/docs/en/scheduled-tasks.md): `/loop` inside an open session.
3. [Automate work with scheduled tasks](https://code.claude.com/docs/en/routines.md): cloud tasks (routines) that run with your laptop closed, on a schedule, a GitHub event or an API call.
4. [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md): `/install-github-app` and `@claude` in issues and PRs.
5. [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview.md), then the [Agent SDK quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart.md) and [Securely deploying AI agents](https://code.claude.com/docs/en/agent-sdk/secure-deployment.md).

**Pick where a scheduled job runs**

| Option | Runs on | Best for |
| --- | --- | --- |
| `/loop` | Your open CLI session | Quick polling while you work |
| Desktop scheduled tasks | Your machine, through the desktop app | Jobs that need local files or uncommitted changes |
| Cloud scheduled tasks (routines) | Anthropic's cloud | Jobs that must run with your computer off, or on GitHub events |
| GitHub Actions | Your CI | Jobs tied to repo events, versioned with your workflows |

**Before any unattended run, answer five questions** (from Best practices): what does done look like; how does it check its own work; what may it touch; what stops it (`--max-turns`, `--max-budget-usd`); and who signs off. Protect `main` with a branch rule the automation can't bypass, and watch the first few runs.

**Headless template:**

```bash
claude -p "Add JSDoc to $file. Reply OK or FAIL." \
  --allowedTools "Read,Edit" \
  --permission-mode dontAsk \
  --max-turns 20 \
  --output-format json
```

**Agent SDK note:** the SDK gives you Claude Code's tools, agent loop and context management as a Python or TypeScript library. It uses API-key billing, not your Pro sign-in.

**Video companion (Udemy):** 109 (scheduling), 110 (headless mode), 111 (routines), Role Play 25.

**Exercises**

- [ ] Write a script that runs `claude -p` over 3 files, then over the whole folder, with a turn cap and an OK/FAIL reply.
- [ ] Install the GitHub app on your practice repo and merge one `@claude` PR after your own review.
- [ ] Create one cloud scheduled task, such as a weekly dependency-update PR, and watch its first three runs.
- [ ] Optional: build a small Agent SDK script, such as a changelog writer.

## Capstone and portfolio (weeks 11–12)

The capstone proves you can take a product from idea to production with Claude Code, using every phase above. Watch the Udemy capstone (112–118) as a guided run, then build your own.

**Brief: a small but real SaaS product.** Pick something you'd use, such as a team standup tracker, an invoice generator or a job-application tracker. It must have:

- Auth, a relational database with migrations, an API and a React or Next.js frontend.
- One external integration through MCP or an API, such as email, payments in test mode, or web search.
- Unit, integration and at least one end-to-end test.
- CI on GitHub that runs lint, typecheck and tests, plus Claude review on every PR.
- A deploy to a free tier (Vercel, Render, Fly.io or similar), with a rollback plan.

**How you must build it**

- [ ] `SPEC.md` written through the interview prompt, plus one architecture decision record in `docs/adr/`.
- [ ] A `CLAUDE.md` under 200 lines, scoped rules, two skills, three enforcing hooks and a read-only reviewer subagent, all committed.
- [ ] Every feature through the Phase 4 loop and shipped with `/ship`. Aim for 10–15 PRs.
- [ ] At least one feature built in a parallel worktree, and one scheduled task running.
- [ ] A security scan with high-severity findings fixed.
- [ ] A README section titled "How I used Claude Code": what you delegated, what you reviewed, what you enforced.

**What makes it portfolio-ready.** Employers now assume you use AI. What stands out is evidence of judgment: a clean PR history, tests that catch real bugs, enforced guardrails, and a clear account of where you overrode the agent.

**Optional next step:** Udemy lectures 132–143 (production readiness and the Claude Certified Architect exam).

## Making the Pro plan last

Pro usage is one pool shared by the Claude app and Claude Code, with a 5-hour session limit and a weekly limit. A 12-week plan fits if you work deliberately.

- **Check `/usage` daily.** It breaks your usage down by skill, subagent, plugin and MCP server, and flags patterns such as long context or cache misses.
- **Match model and effort to the task** (Phase 3). Changing model mid-session breaks the prompt cache, so pick one at the start.
- **`/clear` between tasks**, and don't leave a session idle for long: after the cache expires, the next turn pays full price.
- **Limit background work.** `/loop`, `/goal` checks, subagents, agent teams and `/ship` watches all spend while you aren't typing.
- **When you hit the limit:** write notes for the next session in a file and resume after the reset. In the desktop app you can tick **Auto-continue when limits reset**. Usage credits and Max plans exist if you regularly run out.

**Daily habit checklist**

- [ ] One task, one branch, one session.
- [ ] A check exists before implementation starts.
- [ ] Evidence requested: commands and their output.
- [ ] You review the diff before it's committed.
- [ ] Anything corrected twice goes into `CLAUDE.md`, a skill or a hook.
- [ ] Every Monday, spend 10 minutes on the [What's new](https://code.claude.com/docs/en/whats-new/index.md) weekly digest and the [changelog](https://code.claude.com/docs/en/changelog.md). Claude Code ships changes almost every week.

## Reference pages to keep open

These are look-up pages, not reading assignments. Bookmark them in week 1.

- [CLI reference](https://code.claude.com/docs/en/cli-reference.md): every `claude` flag.
- [Commands](https://code.claude.com/docs/en/commands.md): every slash command and bundled skill.
- [All settings](https://code.claude.com/docs/en/settings-reference.md) and [Environment variables](https://code.claude.com/docs/en/env-vars.md).
- [Tools reference](https://code.claude.com/docs/en/tools-reference.md): what each built-in tool does.
- [Hooks reference](https://code.claude.com/docs/en/hooks.md): event schemas and exit codes.
- [Troubleshooting](https://code.claude.com/docs/en/troubleshooting.md), [Debug your configuration](https://code.claude.com/docs/en/debug-your-config.md) and [Error reference](https://code.claude.com/docs/en/errors.md).
- [Full docs index](https://code.claude.com/docs/llms.txt): every page with a one-line description.

## Sources

- Official Claude Code documentation, code.claude.com/docs, read on 15 December 2026. Each page used is linked in its phase.
- [What's new weekly digest](https://code.claude.com/docs/en/whats-new/index.md) and [changelog](https://code.claude.com/docs/en/changelog?type=company).
- Udemy: *Claude Ecosystem – AI, Code, Cowork, M365 & Certification* (KRISHAI Technologies), used as the video companion.
