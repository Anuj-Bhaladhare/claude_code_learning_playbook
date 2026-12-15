# 0.1 What is Claude Code

> **Phase 0 · How Claude Code works** · Step 1 of 6
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code is an **agentic coding tool**: it reads your codebase, edits files, runs commands and connects to your development tools. You give it a goal, not keystrokes.
- It differs from **autocomplete** (suggests the next lines) and **chat** (answers in a window while you copy and paste) because it **acts**: it opens files, runs your tests and checks the result itself.
- It runs on several surfaces: the **terminal (CLI)**, **IDE extensions** (VS Code, JetBrains), a **desktop app** and the **web** (claude.ai/code). The terminal CLI has the most features.
- It is powerful but not magic. It only knows what it can see or reach, it can be wrong, and **you** stay responsible for reviewing what it does.
- You can choose the **model** behind it. On Pro and higher plans the default is Opus 5.5 at the time of writing. You switch with `/model`.

## What it is

**In plain English:** Claude Code is a coding assistant that does the work instead of only talking about it. You tell it *"add a password-reset endpoint and make the tests pass"*. It looks through your project, writes the code, runs the tests, reads the failures and fixes them, then tells you what it did.

**The precise definition** from the official docs:

> "Claude Code is an agentic coding tool that reads your codebase, edits files, runs commands, and integrates with your development tools."

Two words in that sentence matter most:

| Term | Meaning |
| --- | --- |
| **Agentic** | It works in a loop: it decides what to look at, takes an action, checks the result, and repeats until the task is done. You don't have to drive each step. Step [0.2 The agentic loop](../02-the-agentic-loop/README.md) covers this loop in detail. |
| **Tool** | It is a program running on your machine (or in the cloud) with real access to files and a shell. It is not a website you paste code into. |

Behind Claude Code sits a **Claude model** (such as Opus or Sonnet). The model does the thinking. Claude Code is the layer around it that supplies tools and permissions and manages the conversation. Step [0.3](../03-the-harness-and-tools/README.md) explains this layer, called **the harness**.

### Autocomplete vs chat vs agent

You have probably used the first two kinds of AI coding help already. Claude Code is the third.

```mermaid
flowchart LR
    A["Autocomplete<br/>predicts the next lines<br/>as you type"] --> B["Chat assistant<br/>answers questions;<br/>you copy code across"] --> C["Agent (Claude Code)<br/>reads, edits, runs and<br/>checks the work itself"]
```

| | Autocomplete | Chat assistant | Agentic tool (Claude Code) |
| --- | --- | --- | --- |
| **You give it** | The code you're typing | A question and pasted snippets | A goal and the context |
| **It sees** | The current file, nearby code | Only what you paste | Your whole repo, your shell, connected tools |
| **It does** | Suggests a few lines | Writes an answer | Edits many files, runs commands, tests its own work |
| **Who checks the result** | You, line by line | You, after pasting and running | It checks first (tests, builds); then you review |
| **Best for** | Typing faster | Learning, explaining, one-off snippets | Whole tasks: features, bug fixes, refactors, chores |
| **Your role** | Typist | Copy-paster | Tech lead: set the goal, review the result |

The last row is the main idea of this playbook. With an agent, your job moves from *writing* code to *specifying, checking and reviewing* it. That is the senior-engineer skill set.

## Why it matters

Picture fixing a bug with a chat assistant. You copy the error into the chat. It asks to see a file, so you paste that file. It suggests a fix that calls a helper defined in another file it has never seen. You paste that one too. The fix looks right, so you copy it back and run the tests. One test fails, and you paste the failure. After twenty minutes, most of your time has gone on moving text between two windows.

With Claude Code you write: *"the `/login` endpoint returns 500 when the email has uppercase letters; find out why, fix it, and add a regression test"*. It searches the code itself, finds the helper, makes the fix, writes the test and runs the suite. It shows you the passing output. You spend your time on the part that needs a human: deciding whether the fix is right.

That is why it matters. **The agent removes the copying and pasting, so your attention goes to judgment.** It also explains why the rest of this playbook covers goals, checks and review so much: those are now the work you do.

## How it works

### Where it runs

The docs say: "Claude Code runs on several surfaces: the terminal, IDE extensions, a desktop app, and the web."

| Surface | What it is | Pick it when |
| --- | --- | --- |
| **Terminal (CLI)** | "The full-featured CLI for working with Claude Code directly in your terminal." Start it with `claude`. | You want every feature. **This playbook uses it as the default.** |
| **VS Code** (also Cursor) | An extension with "inline diffs, @-mentions, plan review, and conversation history directly in your editor." | You live in VS Code and like reviewing diffs visually. |
| **JetBrains** | A plugin for IntelliJ IDEA, PyCharm, WebStorm and others, with diff viewing and selection sharing. Needs the CLI installed separately. | You use a JetBrains IDE. |
| **Desktop app** | A standalone app to "review diffs visually, run multiple sessions side by side, schedule recurring tasks, and start cloud sessions." | You want several sessions side by side outside an editor. |
| **Web** | "Run Claude Code in your browser with no local setup," at claude.ai/code. Also in the Claude iOS and Android apps. | You're away from your machine, or want the work to run in the cloud. |

The docs list more places it reaches, which you'll meet in later phases: **CI/CD** (GitHub Actions, GitLab CI/CD) in [Phase 8](../../08-automation/README.md); **Slack** (`@Claude`, on Team and Enterprise plans); **Chrome**, for debugging live web apps; **scheduled tasks**; and the **Agent SDK** for building your own agents.

All these surfaces run the same engine. What you learn in the terminal carries over to the others.

### Account requirements

From the docs: "Most surfaces require a Claude subscription or Anthropic Console account. The Terminal CLI, VS Code, and JetBrains also support third-party providers." The desktop app's Code tab needs a **paid** subscription when you sign in with a claude.ai account. Installation and sign-in are covered in [1.1 Install and sign in](../../01-install-interfaces-sessions/01-install-and-sign-in/README.md).

### What it can do

The overview page groups its abilities like this. Each one has its own phase later in the playbook.

| Ability | Example from the docs | Covered in |
| --- | --- | --- |
| Build features and fix bugs | Describe a feature in plain language, or paste an error message | Phase 4 |
| Automate chores | `claude "write tests for the auth module, run them, and fix any failures"` | Phase 4 |
| Commits and pull requests | `claude "commit my changes with a descriptive message"` | Phase 5 |
| Follow your project's rules | `CLAUDE.md` files, skills such as `/review-pr`, hooks such as auto-formatting after every edit | Phases 2 and 6 |
| Connect to other tools (MCP) | Read design docs, tickets or Slack data | Phase 6 |
| Run agents in parallel | Subagents, background agents, the Agent SDK | Phase 7 |
| Script and pipe it | `tail -200 app.log \| claude -p "Slack me if you see any anomalies"` | Phase 8 |
| Run on a schedule | Cloud scheduled tasks, desktop scheduled tasks, `/loop` | Phase 8 |

### What it can't do (or shouldn't be trusted to do alone)

The docs focus on what it can do. These limits follow from how any agent works, and later phases cover each one:

- **It can't see what isn't there.** Unwritten team decisions, the reason a weird workaround exists, a production incident from last week: if it isn't in the repo, in a connected tool or in your prompt, Claude doesn't know it. → Phase 2 (`CLAUDE.md`) and Phase 4 ("tell Claude what it can't see").
- **It can't know when it's done unless you give it a check.** Without tests, a typecheck or a clear "done when", it stops at "looks right". → Phase 4.
- **It can be confidently wrong.** It's a model, so it can misread code or invent an API that doesn't exist. Ask for evidence (the command and its output), and review the diff. → Phases 4 and 5.
- **It only acts within the permissions you give it.** By default it asks before risky actions. That protects you, and it also means some rules have to be enforced, not just requested. → Phases 2 and 6.
- **Undo has limits.** Claude can roll back the file edits it made. It cannot roll back a database change, a deploy or a message it sent. → [1.6 Checkpointing and rewind](../../01-install-interfaces-sessions/06-checkpointing-and-rewind/README.md).

### Which model does what

Claude Code lets you pick the Claude model behind it. These are the main **aliases** (short names) from the model configuration docs, at the time of writing:

| Alias | What the docs say it's for |
| --- | --- |
| `opus` | "the recommended starting point for most coding and other complex, multi-step work" |
| `sonnet` | "suits lighter, well-scoped tasks" |
| `haiku` | "the fast and efficient Haiku model for simple tasks" |
| `fable` | "your hardest and longest-running tasks" |
| `opusplan` | Uses `opus` in plan mode, then switches to `sonnet` to carry out the plan |
| `default` | Goes back to your account's default model |

- **Default:** on Pro, Max, Ultra, Team, Enterprise and the Anthropic API, the default is **Opus 5.5**.
- **Switch during a session:** `/model sonnet`, or `/model` alone to open a picker.
- **Switch at startup:** `claude --model opus`.

A bigger model is not always the better choice. Smaller models are faster and use less of your plan. Switching model in the middle of a session also has a cost (Phase 3 explains why). For now, keep the default and learn the tool. [3.3 Models and effort](../../03-context-models-and-cost/03-models-and-effort/README.md) teaches how to choose a model per job.

## Hands-on example

You'll install Claude Code properly in Phase 1. If it's already installed, try this now: it shows the difference between an agent and a chat window.

**1. Check that it's installed.**

```bash
claude --version
```

```text
A version number. If you see "command not found", skip ahead to step 1.1 and come back.
```

**2. Start a session inside a project you know well.**

```bash
cd ~/code/your-project
claude
```

On first use it asks you to log in. Then you get an interactive prompt.

**3. Ask a question you could answer yourself, so you can judge the result.**

```text
Give me an overview of this codebase: what it does, the main folders,
how a request flows from the API to the database, and how to run the tests.
```

**What you should see:** Claude doesn't answer straight away. It first runs several actions, such as listing folders, reading files like `package.json` or `README.md`, and searching for routes. Each action shows in the session as it happens. Then it writes an overview.

That's the agentic part: **you didn't paste anything.** Check its answer against what you know. Where was it right? Where did it guess?

**4. Try a one-shot command** (from the docs). This starts Claude with a task straight from your shell:

```bash
claude "explain what the most recently changed file in this repo does"
```

Don't ask it to change code yet. You'll learn to do that safely (with checkpoints and permissions) in Phase 1.

## Use cases

| Situation | How Claude Code helps | Why an agent fits better than chat |
| --- | --- | --- |
| You join a new codebase | Ask for an overview, then trace one feature end to end | It reads dozens of files for you; you'd never paste them all into a chat |
| A bug with a clear symptom | Describe the symptom and ask for a failing test, then the fix | It can run the test to prove both the bug and the fix |
| Boring, repetitive work | Fix lint errors across a project, update dependencies, write release notes | Many files, many runs of a command: work an agent does in a loop |
| A cross-file refactor | Rename a concept everywhere with the tests kept green | It edits many files and re-runs the suite after each change |
| Writing a commit or a PR | `claude "commit my changes with a descriptive message"` | It reads the actual diff instead of your summary of it |
| Analysing logs or output | Pipe output in: `tail -200 app.log \| claude -p "..."` | Fits into shell scripts and CI, not just a chat window |

## Common mistakes

- **Treating it like a chat window** → you paste code into it and describe files it could simply open. **Fix:** point it at things instead: name the file or folder, and let it read them.
- **Dictating every step** ("open file X, go to line 40, change…") → slower and worse results, because you've taken away its ability to look around. **Fix:** give the goal, the context and what "done" means. See [0.6 Delegate, don't dictate](../06-delegate-dont-dictate/README.md).
- **Believing "done, all tests pass" without seeing it** → sometimes it misreads output or skips a step. **Fix:** ask for the command it ran and its output.
- **Assuming it knows your team's unwritten rules** → it follows the patterns it finds in the code, including the ones you want to get rid of. **Fix:** write those rules down in `CLAUDE.md` (Phase 2).
- **Always reaching for the biggest model** → slower sessions, and you hit plan limits sooner. **Fix:** keep the default while learning; choose per task after Phase 3.

## Senior-engineer tips

- **Think of Claude as a fast, very well-read new teammate on day one.** It knows a great deal in general but nothing about your project's history. Brief it the way you would brief that person.
- **Your leverage is in the "done" definition.** A precise goal with a check Claude can run ("the tests in `tests/auth` pass and lint is clean") is worth more than a long prompt.
- **Use the CLI even if you love your IDE.** The terminal has the most features, and it's how scripting, CI and automation work later. Use the IDE extension for reviewing diffs; use both.
- **Don't use it when you're the bottleneck.** If a task needs a decision only you can make (a product trade-off, a sensitive migration), make the decision first, then delegate the work.
- **Stay the reviewer.** An agent that writes 90% of the code doesn't remove the need for review; it makes review the most important thing you do.

## Try it yourself

- [ ] Pick your **practice project** for the whole playbook: something you'd actually use, with an API, a database and a frontend. Write one paragraph describing it in a `NOTES.md`. *(done when: the project exists in a git repo and the paragraph is written)*
- [ ] If Claude Code is installed, ask it for an overview of a codebase you know well. Write down **two things it got right and one thing it got wrong or guessed.** *(done when: you have that list)*
- [ ] Explain the difference between autocomplete, chat and an agent to a non-technical friend in three sentences (Udemy Assignment 11 does the same). *(done when: they could repeat it back)*
- [ ] Look at the model table above and run `/model` once to see which models your plan offers. Don't change anything yet. *(done when: you know your default model)*

## Check your understanding

1. What does "agentic" mean, in one sentence?
2. Name two things Claude Code does that a chat assistant can't.
3. Which surface has the most features, and why does this playbook use it as the default?
4. Give two kinds of information Claude Code cannot know unless you tell it or connect it.
5. You're on a Pro plan and haven't changed anything. Which model are you using, and how would you switch to Sonnet for this session only?

<details>
<summary>Answers</summary>

1. It works in a loop on its own: it gathers context, takes an action, checks the result and repeats until the goal is met, instead of waiting for you to drive each step.
2. Any two of: it reads your repo's files itself; it edits files directly; it runs commands such as tests and builds; it checks its own results; it connects to tools like GitHub or issue trackers.
3. The terminal CLI ("the full-featured CLI"). It has every feature, and it's the base for scripting, CI and automation in later phases.
4. Any two of: unwritten team decisions; why a strange workaround exists; production state, incidents or data in systems it isn't connected to; what "done" means for your task.
5. Opus 5.5, the default on Pro at the time of writing. Run `/model`, highlight Sonnet and press `s` to switch for this session only. Pressing `Enter` instead would also save Sonnet as your default.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `claude` | Starts an interactive session in the current folder |
| `claude "task"` | Starts a session that begins with this task |
| `claude -p "task"` | Runs one task without the interactive session and prints the result (Phase 8) |
| `claude --version` | Shows the installed version |
| `claude --model <alias>` | Starts a session with a chosen model |
| `/model` | Opens the model picker inside a session; `/model <alias>` switches directly |
| claude.ai/code | Claude Code in the browser, with no local setup |
| Model aliases | `opus`, `sonnet`, `haiku`, `fable`, `opusplan`, `default` |

## Sources

**Official docs:**

- [Overview](https://code.claude.com/docs/en/overview.md)
- [Model configuration](https://code.claude.com/docs/en/model-config.md) (aliases, defaults, switching models)

**Video companion (Udemy):** lectures 65 (Introduction of Claude Code), 66 (Claude Code Updated), 67 (Claude Models), 10 (Claude Apps and Extensions). If a video and the docs disagree, follow the docs.

---

[⬅ Phase 0 overview](../README.md) · [⬆ Phase 0](../README.md) · [The agentic loop ➡](../02-the-agentic-loop/README.md)
