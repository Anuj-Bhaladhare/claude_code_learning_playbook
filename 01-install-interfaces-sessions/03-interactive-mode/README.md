# 1.3 Interactive mode and shortcuts

> **Phase 1 · Install, interfaces and sessions** · Step 3 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Interactive mode** is the normal `claude` session in your terminal. A few keys and prefixes make you much faster in it.
- Three prefixes do most of the work: `/` runs a **command or skill**, `@` **mentions a file** (with autocomplete), and `!` runs a **shell command yourself**. Its output goes into the conversation, and Claude responds to it.
- Steering keys from Phase 0: `Esc` stops Claude, type and press `Enter` to queue a message, `Esc` `Esc` to rewind. `Ctrl+B` sends a running command to the **background**; `/tasks` lists and stops background work.
- `/btw <question>` asks a **side question** that never enters the conversation history and uses no tools.
- Paste screenshots with `Ctrl+V` (`Alt+V` on Windows and WSL). For a new line, use `\` + `Enter` (or `Ctrl+J`), which works in every terminal.

## What it is

**In plain English:** interactive mode is the chat-like screen you get when you run `claude`. You type a prompt, Claude works, you steer. This step is about the controls: the keys, prefixes and small commands that turn a slow back-and-forth into a fast one.

The other mode is **non-interactive mode** (`claude -p "..."`), which runs a single prompt and exits. It's covered in Phase 8.

| Term | Meaning |
| --- | --- |
| **Prompt input** | The box at the bottom where you type |
| **Prefix** | A character at the start of your input that changes what it does: `/`, `!`, `@` |
| **Shell mode** | What you're in after typing `!`: your input runs as a shell command |
| **Background task** | A shell command or agent that keeps running while you and Claude do other things |
| **Transcript viewer** | A detailed view of every tool call, opened with `Ctrl+O` |

## Why it matters

Picture two developers doing the same task. The first one switches to another terminal to run the tests, copies the failure and pastes it back. They describe the file Claude should look at in words, and wait for a dev server Claude started in the foreground. They lose a good prompt when they press `Ctrl+C` by accident.

The second one types `! npm test`, so Claude sees the failure immediately. They write `@src/auth/session.ts` to point at the file, press `Ctrl+B` to send the dev server to the background, and press `Up` to recover the cleared prompt.

Same tool, same model, but the second developer finishes in half the time and keeps the context cleaner. The shortcuts are small, but you use them hundreds of times a day.

## How it works

### The three prefixes

| Prefix | What it does | Example |
| --- | --- | --- |
| `/` at the start | Runs a **command** or **skill**. Type `/` to see the list, or `/` plus letters to filter. | `/clear`, `/context`, `/model` |
| `@` | **File path autocomplete.** Inserts a path so Claude knows exactly which file you mean. | `explain @src/auth/session.ts` |
| `!` at the start | **Shell mode:** you run the command yourself, without Claude interpreting or approving it | `! npm test`, `! git status` |

Two smaller ones: `?` on an empty input toggles the **shortcut help panel**, and `:` starts an emoji shortcode.

**`!` shell mode in detail.** From the docs, shell mode:

- **adds the command and its output to the conversation context**;
- shows output in real time and supports `Ctrl+B` to background it;
- doesn't need Claude to interpret or approve the command;
- autocompletes from earlier `!` commands (press `Tab`) and completes file paths.

Then *"Claude automatically responds to the output once it lands in the transcript"*. So `! npm test` gets you an explanation of the failures with no second prompt. That response **costs the same as a normal prompt**. If you only want the output added to the context with no reply, set `respondToBashCommands` to `false` in `settings.json`.

To leave shell mode, press `Escape`, `Backspace` or `Ctrl+U` on an empty prompt.

> `!` is CLI-only. In the VS Code panel, use the CLI in the integrated terminal ([1.2](../02-vs-code-and-desktop/README.md)).

### Keys to know on day one

From the Interactive mode docs' "General controls" table:

| Key | What it does |
| --- | --- |
| `Esc` | Interrupt Claude mid-turn, keeping the work so far; close a dialog; on a permission prompt, decline |
| Type + `Enter` while Claude works | **Queue** a message; Claude reads it after its current tool calls ([0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md)) |
| `Esc` `Esc` | With text: clear it (recover with `Up`). Empty prompt: open the **rewind** menu |
| `Ctrl+C` | Interrupt a running operation. Nothing running: the first press clears the prompt, the second exits |
| `Ctrl+D` | Exit (press twice) |
| `Shift+Tab` | Cycle permission modes: `default` (labeled Manual), `acceptEdits`, `plan`, then `bypassPermissions` and `auto` where available |
| `Up` / `Down` | Move through prompt history (it includes past sessions in this project) |
| `Ctrl+R` | Reverse-search prompt history |
| `Ctrl+O` | Toggle the transcript viewer (every tool call, timestamps, model per message) |
| `Ctrl+B` | Send running Bash commands and agents to the background (tmux users: press twice) |
| `Ctrl+T` | Toggle Claude's **task checklist** (not background tasks; use `/tasks` for those) |
| `Ctrl+L` | Redraw the screen if the display is garbled |
| `Tab` | Accept an autocomplete suggestion |

**Keys that save a prompt you're writing:**

| Key | What it does |
| --- | --- |
| `Ctrl+G` | Open the prompt in your text editor, good for long prompts |
| `Ctrl+S` | Stash the current input and clear the prompt; press again on an empty prompt to restore it |
| `Up` right after `Ctrl+C` cleared a draft | Bring the cleared draft back |
| `Ctrl+_` | Undo the last edit in the input |

**Model and thinking:**

| Key (macOS / Windows and Linux) | What it does |
| --- | --- |
| `Option+P` / `Alt+P` | Switch model without clearing your prompt |
| `Option+T` / `Alt+T` | Toggle extended thinking. No effect on Opus 5.5, Sonnet 5.5, Haiku 5.5 or Fable models, which always use it. |

> **macOS note:** most `Option`/`Alt` shortcuts need your terminal to treat Option as **Meta**. Step [1.7](../07-terminal-setup-and-troubleshooting/README.md) covers terminal setup.

### Writing multi-line prompts

Pressing `Enter` sends. For a new line instead:

| Method | Works in |
| --- | --- |
| `\` then `Enter` | All terminals |
| `Ctrl+J` | Any terminal, no setup |
| `Shift+Enter` | iTerm2, WezTerm, Ghostty, Kitty, Warp, Windows Terminal 1.25+; other terminals need setup |
| `Option+Enter` | macOS, after enabling Option as Meta |
| Paste | Pasted code blocks and logs keep their line breaks |

### Images and screenshots

Paste an image from the clipboard with `Ctrl+V`, or `Cmd+V` in iTerm2, or `Alt+V` on Windows and WSL. It appears as an `[Image #N]` chip at the cursor, so you can refer to it:

```text
[Image #1] is the signup page on mobile. The submit button is cut off. Fix the layout.
```

On WSL, use `Alt+V` if your terminal intercepts `Ctrl+V`.

### Background commands

Long-running commands (dev servers, watch modes, slow test suites, `docker`) shouldn't block your session.

- **Start one in the background:** ask Claude to run it in the background, or press `Ctrl+B` while a Bash command is running.
- Claude gets a task ID right away and keeps working. The output goes to a file Claude can read.
- **See and stop them:** `/tasks` lists running shells and subagents.
- A command that hits its timeout moves to the background automatically, unless it starts with `sleep`.
- Background tasks are cleaned up when Claude Code exits. In local sessions they have no time limit.

### Side questions with `/btw`

Sometimes you need a quick answer without derailing the main task: *"what was that config file called?"*

```text
/btw what was the name of that config file again?
```

From the docs:

- It answers from what's **already in the conversation**, using **no tools**.
- The question and answer **never enter the conversation history**. They appear in an overlay you dismiss with `Space`, `Enter` or `Escape`.
- You can run it **while Claude is working**; it doesn't interrupt the turn.
- If the answer needs tools (searching, reading new files), press `f` in the overlay to fork it into a background subagent.

Rule of thumb from the docs: use `/btw` for what Claude **already knows**; use a subagent to find something new.

### Other helpful features

| Feature | How |
| --- | --- |
| **Review changes** | `/diff` shows a diff of the changes |
| **Prompt suggestions** | A grey suggested prompt may appear; press `Tab` or `Right` to accept it, or just start typing to dismiss it |
| **Session recap** | Come back to an unfocused terminal and you may see a one-line recap; `/recap` gives one on demand |
| **Vim editing** | `/config` → Editor mode (or `"editorMode": "vim"` in `~/.claude/settings.json`) |
| **Waiting at a usage limit** | On claude.ai plans, Claude Code can wait for the limit to reset and continue; cancel with `Esc` on an empty prompt |

## Hands-on example

Use your `~/loop-demo` copy (or your practice project). Start clean: `git checkout . && git clean -fd`. Then run `claude`.

**1. Point at a file with `@`.** Type `@text` and press `Tab` to complete the path:

```text
explain @text_utils.py in three bullet points
```

**2. Run the tests yourself with `!`.**

```text
! python3 -m unittest
```

**What you should see:** the test output in your session, then Claude commenting on it without being asked (the failing `slugify` test from Phase 0, if you haven't fixed it). Remember: that reply costs a normal prompt.

**3. Start a background server and manage it.**

```text
Start `python3 -m http.server 8000` in the background, then tell me the URL.
```

Then:

```text
/tasks
```

**What you should see:** the server listed as a running task. Stop it from `/tasks`. (If Claude runs it in the foreground instead, press `Ctrl+B` while it's running.)

**4. Ask a side question while Claude works.** Give Claude a longer task:

```text
add docstrings with examples to every function in text_utils.py and run the tests
```

While it works, type:

```text
/btw in the test run from earlier, what did the failing test expect?
```

**What you should see:** an overlay with the answer, taken from the `!` output already in the conversation, while Claude keeps working. Dismiss it with `Esc`. Afterwards, notice that the side question isn't in the conversation.

**5. Practise the prompt keys.**
- Write a two-line prompt using `\` + `Enter`.
- Type a long prompt, press `Ctrl+C` to clear it, then press `Up` to bring it back.
- Press `Ctrl+R` and type `unittest` to find your earlier `!` command.
- Press `?` on an empty prompt to see the shortcut panel for your terminal.

## Use cases

| Situation | Shortcut |
| --- | --- |
| Show Claude a failing test run | `! npm test` (or your test command) |
| A UI bug you can see but hard to describe | Screenshot, then `Ctrl+V` / `Alt+V` and a one-line description |
| A dev server or watch mode during a session | Ask for it in the background, or press `Ctrl+B`; manage with `/tasks` |
| A quick "what was that again?" mid-task | `/btw` |
| Writing a long, careful prompt (a spec, a bug report) | `Ctrl+G` to write it in your editor |
| Re-running a prompt from earlier this week | `Ctrl+R` and a word from it |

## Common mistakes

- **Running `!` commands that print a lot** → everything goes into the context, and Claude responds to it at normal prompt cost. **Fix:** filter the output (`! npm test 2>&1 | tail -50`), or ask Claude to run it so it can decide what to read.
- **Running a dev server in the foreground** → the session is stuck waiting. **Fix:** ask for the background, or press `Ctrl+B`; stop it later from `/tasks`.
- **Expecting `/btw` to look things up** → it has no tools and only answers from the conversation. **Fix:** press `f` to fork it to a subagent, or ask normally.
- **Confusing `Ctrl+T` with `/tasks`** → `Ctrl+T` shows Claude's to-do checklist; `/tasks` shows running background work. **Fix:** use `/tasks` to manage servers and long commands.
- **Losing a long prompt to `Ctrl+C`** → it feels gone. **Fix:** press `Up` right away to bring the cleared draft back, or use `Ctrl+S` to stash a prompt on purpose.

## Senior-engineer tips

- **Use `!` to hand over evidence, not to replace Claude.** It's best for showing Claude something you've already decided to run. For investigation, let Claude choose the commands.
- **Keep `/btw` for memory questions.** It costs little and keeps the main thread clean. That matters in long sessions where every message is re-sent.
- **Background anything that doesn't finish on its own.** A server in the foreground blocks the loop; in the background it becomes something Claude can check.
- **Learn five keys well, not fifty.** `Esc`, `Ctrl+B`, `Ctrl+R`, `Ctrl+O` and `Shift+Tab` cover most of a day. Add others when you notice a repeated annoyance.
- **Read the transcript when something seems off.** `Ctrl+O` shows what Claude actually ran. It's the fastest way to check a claim like "I ran the tests".

## Try it yourself

- [ ] On your practice project, run your test command with `!` and let Claude explain the result. *(done when: Claude replied to the output without a second prompt)*
- [ ] Paste a screenshot of your app's UI into a prompt. *(done when: you've seen an `[Image #1]` chip and Claude described the image)*
- [ ] Start your dev server in the background, check it with `/tasks`, and stop it there. *(done when: `/tasks` shows nothing running)*
- [ ] Use `/btw` once during a long task. *(done when: you've confirmed the question isn't in the conversation afterwards)*

## Check your understanding

1. What's the difference between typing `run the tests` and `! npm test`?
2. Does the output of a `!` command go into Claude's context? What happens next, and what does it cost?
3. How do you get a new line in your prompt in any terminal?
4. What are two differences between `/btw` and a normal prompt?
5. What's the difference between `Ctrl+T` and `/tasks`?

<details>
<summary>Answers</summary>

1. `run the tests` asks Claude to decide how to run them (it may ask permission and choose the command). `! npm test` runs exactly that command yourself, immediately, without Claude interpreting or approving it.
2. Yes, the command and its output are added to the context. Claude then responds to the output automatically, which costs the same as a normal prompt. Set `respondToBashCommands` to `false` to turn off the automatic reply.
3. `\` followed by `Enter`, or `Ctrl+J`.
4. Any two of: it never enters the conversation history; it uses no tools and answers only from the existing context; it can run while Claude is working without interrupting it.
5. `Ctrl+T` toggles Claude's task checklist (its to-do list). `/tasks` shows and stops running background shells and subagents.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/` | Command or skill menu |
| `@path` | File path autocomplete |
| `! <command>` | Run a shell command yourself; output goes into the context |
| `?` (empty prompt) | Shortcut help |
| `Esc` / `Esc` `Esc` | Interrupt / clear input or open rewind |
| `Ctrl+C` / `Ctrl+D` | Interrupt or clear / exit |
| `Shift+Tab` | Cycle permission modes |
| `Ctrl+B` | Background a running command or agent |
| `/tasks` | List and stop background tasks |
| `/btw <question>` | Side question; not saved in history; no tools |
| `Ctrl+V` / `Alt+V` | Paste an image (`Alt+V` on Windows and WSL) |
| `\` + `Enter`, `Ctrl+J` | New line in the prompt |
| `Ctrl+R` | Search prompt history |
| `Ctrl+O` | Transcript viewer |
| `Ctrl+G` | Edit the prompt in your text editor |
| `Ctrl+S` | Stash or restore the prompt |
| `Option+P` / `Alt+P` | Switch model |
| `/diff`, `/recap` | Review changes; one-line session recap |

## Sources

**Official docs:**

- [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): keyboard shortcuts, multiline input, quick commands, shell mode, background Bash commands, queued messages, `/btw`, task list, prompt suggestions, session recap, vim mode
- [Glossary](https://code.claude.com/docs/en/glossary.md): non-interactive mode

**Video companion (Udemy):** lecture 73 (Sessions, Commands, and Modes in Claude Code).

---

[⬅ VS Code and the desktop app](../02-vs-code-and-desktop/README.md) · [⬆ Phase 1](../README.md) · [Slash commands ➡](../04-slash-commands/README.md)
