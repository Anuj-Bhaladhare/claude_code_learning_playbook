# 0.3 The harness and its tools

> **Phase 0 · How Claude Code works** · Step 3 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code has two parts: the **model**, which reasons, and the **harness**, the layer around the model that gives it tools and manages what it sees.
- **Tools** are what let Claude act. They fall into five groups: **file operations, search, execution, web and code intelligence**.
- Each tool has an exact name, such as `Read`, `Edit`, `Write`, `Bash` or `WebFetch`. You use those names in permission rules, subagent definitions and hooks later on.
- When you run `claude` in a folder, Claude can reach **your project files, your terminal, your git state, your `CLAUDE.md`, auto memory and any extensions you've configured**.
- The harness keeps you safe in two ways. **Checkpoints** let you undo file edits. **Permissions** decide what Claude may do without asking.

## What it is

**In plain English:** the model is the brain. It reads, reasons and decides. On its own it can only produce text. The **harness** is everything around the brain that turns its decisions into real actions: it reads the file, runs the command, shows you the diff and asks your permission. It also decides what the model gets to see.

**From the official docs:**

> "The agentic loop is powered by two components: models that reason and tools that act. Claude Code is the layer around the model that provides the tools and manages the context the model sees. This surrounding layer is what the term **agentic harness** refers to."

```mermaid
flowchart LR
    subgraph H["Harness (Claude Code)"]
        direction TB
        PE["Permissions<br/>allowed? ask? deny?"] --> T["Tools<br/>Read · Edit · Bash · WebFetch…"]
        T --> CP["Checkpoints<br/>snapshot edited files"]
    end
    M["Model<br/>(Opus, Sonnet…)<br/>reasons and decides"] -- "tool call:<br/>Read src/app.ts" --> PE
    T -- "tool result:<br/>file contents" --> M
    T <--> W["Your machine and services<br/>files · shell · git · web · MCP servers"]
```

Every action follows the same path. The model asks for a tool. The harness checks permissions, runs the tool, takes snapshots of any files it edits, and returns the result. The result goes back to the model as new context. That round trip is one turn of the [agentic loop](../02-the-agentic-loop/README.md).

## Why it matters

Knowing where the model ends and the harness begins answers three questions you'll keep running into.

1. **"Why did Claude do that?"** The model decided, based on what the harness showed it. If it did something odd, ask what it could see. Usually a piece of context was missing.
2. **"Can I trust this rule to hold?"** An instruction in a prompt is read by the *model*, which usually follows it. A permission rule or hook is enforced by the *harness*, every time. Step [0.4](../04-deterministic-vs-model-followed-rules/README.md) builds on this.
3. **"How do I configure this?"** Nearly everything you set up later configures the harness: permission rules name tools, hooks match tool names, and subagents get a list of tools. Learning the tool names now makes all of that easier.

## How it works

### The five groups of tools

The docs say the built-in tools "generally fall into five categories, each representing a different kind of agency":

| Category | What Claude can do |
| --- | --- |
| **File operations** | Read files, edit code, create new files, rename and reorganize |
| **Search** | Find files by pattern, search content with regex, explore codebases |
| **Execution** | Run shell commands, start servers, run tests, use git |
| **Web** | Search the web, fetch documentation, look up error messages |
| **Code intelligence** | See type errors and warnings after edits, jump to definitions, find references (requires code intelligence plugins) |

Claude also has tools for orchestration, such as spawning subagents and asking you questions.

### The core tools by name

The tools reference lists more than 50 tools. These are the ones you'll see most often. The docs: *"The tool names are the exact strings you use in permission rules, subagent tool lists, and hook matchers."*

| Tool | What it does | Asks permission? |
| --- | --- | --- |
| `Read` | "Reads the contents of files." | No |
| `Edit` | "Makes targeted edits to specific files." | Yes |
| `Write` | "Creates or overwrites files." | Yes |
| `Bash` | "Executes shell commands in your environment." | Yes |
| `PowerShell` | "Executes PowerShell commands natively." (Windows) | Yes |
| `Glob` | "Finds files based on pattern matching." | No |
| `Grep` | "Searches for patterns in file contents." | No |
| `WebFetch` | Fetches content from a URL | Yes |
| `WebSearch` | Performs web searches | Yes |
| `LSP` | Code intelligence via language servers: definitions, references, type errors | No |
| `Agent` | Starts a subagent with its own context window (Phase 7) | No |
| `Skill` | Runs a skill in the main conversation (Phase 6) | Some skills |
| `AskUserQuestion` | Asks you multiple-choice questions | No |
| `ToolSearch` | Finds and loads deferred tools, such as MCP tools, when needed | No |

**How to read the "Asks permission?" column.** It shows whether the tool prompts you in **Manual** mode, for paths inside your project. There are three details to know:

- Tools marked "No", such as `Read`, `Grep` and `Glob`, **still ask** for paths outside the working directory.
- `Bash` is marked "Yes", but it runs a built-in set of **read-only commands** without asking.
- In **auto** mode, a background classifier decides most of these instead of prompting you.

> **Your tool list may differ.** At the time of writing, the docs say `Glob` and `Grep` are absent by default on macOS, Linux and WSL. Tools also appear or disappear depending on your platform, settings, version and extensions. The [Tools reference](https://code.claude.com/docs/en/tools-reference.md) is the source of truth.

### How two key tools behave

You don't need to memorise these details, but they explain things you'll see in sessions.

**`Edit` replaces exact text.** It swaps one exact string for another, and that string must match exactly (whitespace included) and appear exactly once. Claude normally has to **read a file before editing it** in the same conversation. That's why you'll see a `Read` right before most `Edit`s.

**`Bash` runs each command in a separate process.** That has some practical effects:

| Behaviour (from the docs) | What it means for you |
| --- | --- |
| "Environment variables don't persist. An `export` in one command won't be available in the next." | Don't rely on Claude exporting a variable in one step and using it in the next. |
| A `cd` carries over only if the command succeeds and ends inside the project (or an added working directory). Otherwise the shell resets to the project folder. | Claude's shell stays anchored to your project. |
| The shell sources `~/.zshrc` or `~/.bashrc`. | Your aliases and PATH are available. |
| "Activate your virtualenv or conda environment before launching Claude Code." | Start `claude` from a shell where your environment is already active. |
| Default timeout: 2 minutes (`BASH_DEFAULT_TIMEOUT_MS`); maximum: 10 minutes (`BASH_MAX_TIMEOUT_MS`). A foreground command that hits its timeout moves to the background. | Long builds keep running; list and stop them with `/tasks`. |

### Extensions add more tools

The built-in tools are only the start. Later phases add more through the harness:

- **MCP servers** add custom tools that connect to outside systems such as databases, issue trackers or search (Phase 6). Their tool definitions load **on demand** through `ToolSearch`, so idle servers cost little context.
- **Skills** run through the existing `Skill` tool. They don't add new tool entries (Phase 6).
- **Subagents** run through the `Agent` tool, each with its own tool list (Phase 7).
- **Code intelligence plugins** turn on the `LSP` tool (Phase 6).

### What Claude can access

From the docs: "When you run `claude` in a directory, Claude Code gains access to:"

| Access | Details |
| --- | --- |
| **Your project** | "Files in your directory and subdirectories, plus files elsewhere, depending on your permission mode." |
| **Your terminal** | "Any command you could run: build tools, git, package managers, system utilities, scripts. If you can do it from the command line, Claude can too." |
| **Your git state** | "Current branch, uncommitted changes, and recent commit history." |
| **Your `CLAUDE.md`** | Your project's instructions and conventions, loaded every session. Claude can read an `AGENTS.md` in place of a `CLAUDE.md`. |
| **Auto memory** | Things Claude saved while working with you. The first 200 lines or 25 KB of `MEMORY.md` load at session start. |
| **Extensions you configure** | MCP servers, skills, subagents, and Claude in Chrome for browser interaction. |

Read the terminal row twice: **"If you can do it from the command line, Claude can too."** That includes deleting files, pushing to git and calling production APIs if your shell has the credentials. Claude runs with your user's power. Permissions (below and in Phase 2) decide how much of that power it uses without asking.

The docs also list three **execution environments**:
- **Local** is the default, with full access to your files, tools and environment.
- **Cloud** runs on Anthropic-managed VMs, or on self-hosted environments your organization runs.
- **Remote Control** is your own machine, controlled from a browser.

### Safety at a glance: checkpoints and permissions

The harness gives you two safety nets. Each gets its own step later.

**Checkpoints: undo for file edits.** "Claude Code snapshots the files Claude edits so you can restore those files." Press `Esc` twice (on an empty input) to rewind, or ask Claude to undo. Know the limits:

- They cover **only file changes**, and a restore skips symlinked and hard-linked files.
- "Actions that affect remote systems (databases, APIs, deployments) can't be checkpointed."
- They are separate from git, so keep committing.

→ [1.6 Checkpointing and rewind](../../01-install-interfaces-sessions/06-checkpointing-and-rewind/README.md)

**Permissions: what Claude may do without asking.** Press `Shift+Tab` to cycle through the permission modes:

| Mode | Behaviour (from the docs) |
| --- | --- |
| **Manual** | "Claude asks before file edits and shell commands" |
| **Accept edits** | Edits files and runs common filesystem commands like `mkdir` without asking; still asks for other commands that aren't read-only |
| **Plan** | "Claude explores and proposes a plan before starting the work" |
| **Auto** | "a classifier reviews most actions in the background and blocks the risky ones instead of asking you" |

You can also write **permission rules** that name tools. This is where tool names start to matter:

```json
{
  "permissions": {
    "allow": ["Bash(npm test)", "Bash(git status)"],
    "deny": ["Read(./.env)"]
  }
}
```

The rule format is `ToolName(specifier)`. A `Read(...)` deny rule also blocks `Edit` and `Write` on that path. → [2.6 Permission modes](../../02-memory-and-configuration/06-permission-modes/README.md) and [2.7 Permission rules](../../02-memory-and-configuration/07-permission-rules/README.md)

## Hands-on example

Use the [`loop-demo`](../02-the-agentic-loop/examples/loop-demo/) project from step 0.2 (or any small repo). This time the goal isn't to fix anything. It's to **see the harness at work**.

**1. Ask Claude what tools it has.**

```bash
cd ~/loop-demo
claude
```

```text
List the tools you have available in this session, grouped into: file operations,
search, execution, web, code intelligence, and other. One line each.
```

**What you should see:** a grouped list with names like `Read`, `Edit`, `Write` and `Bash`. Compare it with the tables above. Note anything that's missing or extra on your machine.

**2. Watch which tools a simple question uses.**

```text
Where is slugify defined, and what calls it? Don't change anything.
```

**What you should see:** only reading and searching, with no edits. Searches may show up as `Bash` commands (such as `grep`) rather than a separate search tool, depending on your platform. Press `Ctrl+O` to open the **transcript viewer** and see each tool call and its result in full. Press `Ctrl+O` again to close it.

**3. See a harness rule in action: environment variables don't persist.**

```text
Run `export DEMO_VAR=hello` as one Bash command, then `echo "value: $DEMO_VAR"`
as a separate Bash command. Tell me what the second command printed and why.
```

**What you should see:** the second command prints `value:` with nothing after it. Each Bash command runs in its own process, so the `export` didn't carry over. That's harness behaviour, not a model mistake.

**4. Meet a permission prompt.** Press `Shift+Tab` until the status bar shows Manual mode (if your version labels it differently, pick the mode that asks before edits). Then:

```text
Add a docstring example to reading_time in text_utils.py.
```

**What you should see:** a `Read` of the file, then a prompt asking you to approve the `Edit`. Approve it and check with `git diff`. Then undo it with `Esc` `Esc` or `git checkout .`.

## Use cases

| Situation | What knowing the harness helps you do |
| --- | --- |
| Claude "forgets" a variable it exported earlier | Recognise Bash's separate processes and ask for one combined command |
| Your Python tests fail with "module not found" in Claude's shell | Activate your virtualenv **before** starting `claude` |
| You want Claude to stop asking before every `npm test` | Write an `allow` rule naming `Bash(npm test)` (Phase 2) |
| You never want Claude to read secrets | A `deny` rule on `Read(...)`, enforced by the harness (Phase 2) |
| A subagent should review code but never change it | Give it only read tools: `Read`, `Grep`, `Glob` (Phase 7) |
| Claude needs data from a system with no CLI | Add an MCP server, which brings new tools (Phase 6) |

## Common mistakes

- **Blaming the model for harness behaviour** → you re-prompt over and over when the cause was a lost `export` or a permission denial. **Fix:** check the tool result in the transcript (`Ctrl+O`) before you correct Claude.
- **Starting `claude` before activating your environment** → wrong Python, missing packages, failing commands. **Fix:** activate the virtualenv, conda env or nvm version first, then run `claude`.
- **Assuming Claude can't do something because it's "just a chat"** → you run commands yourself and paste the output back in. **Fix:** remember it has your terminal. Ask it to run the command.
- **Forgetting Claude has your shell's power** → it can push, delete or call production APIs if your credentials allow. **Fix:** keep production credentials out of your dev shell, and use permission rules for anything dangerous.
- **Treating checkpoints as a full undo** → a database migration or a deploy can't be rewound. **Fix:** commit often, and control remote actions with permissions.

## Senior-engineer tips

- **Learn the tool names once; you'll use them everywhere.** Permission rules, hook matchers, subagent `tools:` lists, `--allowedTools` and skill `allowed-tools` all use the same names.
- **Give Claude a narrow toolbox when the job is narrow.** A reviewer only needs read tools. Fewer tools means fewer ways to go wrong, and the harness enforces the limit.
- **Prefer a CLI that's already installed over a new MCP server.** If `gh` or `aws` is on your PATH, Claude can usually just use it through `Bash`.
- **Design your environment for the agent.** Fast tests, one-command builds and clear error output make the verify phase cheap. What helps a new teammate helps Claude.
- **Read tool calls the way you'd read a junior's terminal history.** Which files did it open? Did it run the tests or only claim to? The transcript is the evidence.

## Try it yourself

- [ ] Ask Claude to list its tools on your machine and compare with the "core tools" table. *(done when: you've noted at least one difference, or confirmed there are none)*
- [ ] In a session on your practice project, open the transcript with `Ctrl+O` after a task and label each tool call by category. *(done when: you've labelled at least five calls)*
- [ ] Find out what your project needs active before `claude` starts (a virtualenv, a Node version, environment variables) and write it down in your `NOTES.md`. *(done when: Claude can run your tests first try in a fresh session)*
- [ ] Write down three things that must never happen in your practice project (for example, "never touch production data"). For each, write which tool could cause it, such as `Bash`, `Edit` or `Read`. You'll decide how to enforce them in step 0.4. *(done when: each rule names a tool)*

## Check your understanding

1. In one sentence each: what does the model do, and what does the harness do?
2. Name the five categories of built-in tools.
3. Claude ran `export API_URL=...` and the next command couldn't see it. Why?
4. Which can't checkpoints undo: an edit to `src/app.ts`, a database migration Claude ran, or a deleted test file?
5. Why does it matter that tool names like `Bash` and `Read` are exact strings?

<details>
<summary>Answers</summary>

1. The model reasons about the task and decides which tool to call. The harness supplies the tools, runs them (checking permissions and taking checkpoints), and manages what context the model sees.
2. File operations, search, execution, web and code intelligence.
3. The `Bash` tool runs each command in a separate process, so environment variables don't persist between commands.
4. The database migration. Checkpoints cover only file changes, not remote systems like databases, APIs or deployments. (The edit and the deleted file can be restored, unless they were symlinks or hard links.)
5. The same names are used in permission rules, hook matchers, subagent tool lists and CLI flags. A rule only works if the name is exactly right.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Model vs harness | The model reasons; the harness provides tools, permissions, checkpoints and context |
| `Read` / `Edit` / `Write` | Read a file / replace exact text in a file / create or overwrite a file |
| `Bash` | Run a shell command, each in its own process |
| `WebFetch` / `WebSearch` | Fetch a URL / search the web |
| `Agent` / `Skill` | Start a subagent / run a skill |
| `Ctrl+O` | Open or close the transcript viewer (see every tool call) |
| `/tasks` | List and stop background commands |
| `Shift+Tab` | Cycle permission modes |
| `Esc` `Esc` | Open rewind (restore checkpointed files) |
| `ToolName(specifier)` | Permission rule format, e.g. `Bash(npm test)`, `Read(./.env)` |
| `BASH_DEFAULT_TIMEOUT_MS` | Bash command timeout (default 2 minutes) |

## Sources

**Official docs:**

- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): models and tools, tool categories, what Claude can access, environments, checkpoints and permissions
- [Tools reference](https://code.claude.com/docs/en/tools-reference.md): tool names, permission column, rule format, Bash and Edit behaviour
- [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): `Ctrl+O` transcript viewer

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ The agentic loop](../02-the-agentic-loop/README.md) · [⬆ Phase 0](../README.md) · [Deterministic vs model-followed rules ➡](../04-deterministic-vs-model-followed-rules/README.md)
