# 1.2 VS Code and the desktop app

> **Phase 1 · Install, interfaces and sessions** · Step 2 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code has graphical interfaces besides the terminal. The **VS Code extension** (also in Cursor) puts a chat panel in your editor. The **desktop app** has a **Code** tab for running sessions outside any editor.
- The VS Code extension gives you **inline diffs**, **@-mentions**, **plan review as a Markdown document** and a **sessions list**. By default Claude sees your open file and your selected text.
- The extension and the CLI **share conversation history and settings**. You can start in one and continue in the other.
- Some commands and the `!` shell shortcut are **CLI-only**. Running `claude` in VS Code's integrated terminal gives you the CLI *and* editor integration.
- The desktop app adds visual diff review with comments, several sessions side by side, a browser preview pane, and cloud sessions. Move a terminal session there with `/desktop`.

## What it is

**In plain English:** the engine is the same everywhere; only the window around it changes. The terminal is a text interface. VS Code and the desktop app are graphical windows on the same Claude Code, with the same agentic loop, tools, `CLAUDE.md` and settings.

| Interface | What it is |
| --- | --- |
| **VS Code extension** | A chat panel inside VS Code (and Cursor and other VS Code-based editors). Extension ID: `anthropic.claude-code`. |
| **JetBrains plugin** | The same idea for IntelliJ, PyCharm, WebStorm and others. It needs the CLI installed separately. Not covered in depth here. |
| **Desktop app** | A standalone app. *"In the Claude Desktop app, Claude Code is the **Code** tab."* The app also has chat and Cowork. |
| **CLI in the IDE terminal** | Plain `claude` running in VS Code's integrated terminal, connected to the editor for selections and diagnostics. |

## Why it matters

The terminal has every feature, but reviewing a twelve-file change as text diffs in a scrolling terminal is tiring, and tired reviewers approve things they shouldn't. Graphical interfaces make **review** easier: side-by-side diffs, accepting or rejecting changes one at a time, commenting on a plan line by line.

There's a cost to knowing only one interface. Someone who only uses the VS Code panel hits a wall when they need `!` shell mode, a script with `claude -p`, or a CLI-only command. Someone who only uses the terminal reviews big diffs the hard way. The skill is **picking the interface for the job**, knowing that everything you set up (sessions, `CLAUDE.md`, settings) carries over.

## How it works

### VS Code: install and first conversation

**Requirements** (from the docs): VS Code **1.94.0 or later**, and a paid Claude plan (Pro, Max, Ultra, Team or Enterprise) or a Claude Console account.

**Install:** open the Extensions view, search for **Claude Code**, and install the one from Anthropic (`anthropic.claude-code`). For a guided tour, open the Command Palette (`Ctrl+Shift+P` on Windows/Linux, `Cmd+Shift+P` on Mac) and run **Claude Code: Open Walkthrough**.

**First conversation** (steps from the docs):

1. **Open the chat panel.** Open any file, then click the **Claude icon** (an orange starburst) at the top right of the editor.
2. **Sign in.** Click **Claude.ai subscription** (paid plan) or **Anthropic Console**, and finish in your browser.
3. **Ask a question.** Type in the prompt box and press `Enter`. `Shift+Enter` adds a new line.
4. **Ask for an edit.** On recent versions (v2.1.283 or later), conversations start in **auto mode**, so Claude edits without asking. To approve each edit, switch to **Manual** mode.

The extension *"includes its own copy of Claude Code for the chat panel"*. It does **not** add the `claude` command to your terminal, so install the CLI too ([1.1](../01-install-and-sign-in/README.md)).

### VS Code: the parts you'll use

**Ways to open Claude:**

| Method | Result |
| --- | --- |
| Claude icon at the top right of the editor | Chat panel (needs a file open) |
| **Claude Code** in the Status Bar | Chat panel, with or without a file open |
| Claude icon in the Activity Bar | Sessions list (past and running conversations) |
| Command Palette → **Claude Code: Open in New Tab** | A new chat tab, e.g. for parallel work |
| `Ctrl+Esc` (Linux), `Alt+Y` (Windows), `Cmd+Esc` (Mac) | Focus the Claude input |

**Giving Claude context:**

| You want to | Do |
| --- | --- |
| Point at a file or folder | Type `@` and part of the name (e.g. `@auth`), or right-click in the Explorer → **Claude Code: Add to Chat** |
| Point at specific lines | Select them and press `Alt+K` (Windows/Linux) or `Option+K` (Mac). This inserts a reference like `@app.ts#5-10`. |
| Share your selection | Automatic: Claude sees the open file and your selection. Click the **X** next to the line count to exclude one selection. |
| Share terminal output | Type `@terminal:` followed by the terminal's title |
| Share an image | Paste it, or click **+** → **Attach file** |

**Permission modes** are chosen at the bottom of the prompt box. There's no `Shift+Tab` cycling here; you click the mode name:

| Mode | Behaviour (from the docs) |
| --- | --- |
| **Auto** | "a second model reviews most actions instead of asking you" |
| **Manual** | "Claude asks permission before file edits and most shell commands" |
| **Plan** | "Claude describes what it intends to do and waits for your approval before making changes" |
| **Accept edits** | "Claude edits most files in your workspace without asking" |

**Reviewing edits.** In Manual mode, each edit opens as a **diff in the editor**. For diffs with up to 100 changes, you get **Accept this change** / **Reject this change** buttons under each one, and you can type into the diff to rewrite a change. Finish by clicking **Yes** or **No** in the chat panel.

> **Careful:** leave the diff open and unsaved until you click Yes or No. The docs warn: *"If you save the diff, you can accept the edit by accident. If you close it, you lose your adjustments and can reject the edit."*

Other review tools:
- **Review Session Changes** (Command Palette) shows every file Claude edited in this session as a read-only diff. It skips files changed only by shell commands.
- To undo, hover over the message you sent before the edits, click its curved-arrow button, and choose **Rewind code to here**.

**Plan review.** Switch to **Plan** mode (or type `/plan fix the auth bug`). The finished plan *"opens in the editor as a Markdown document"*, where you can add inline comments before you accept or send feedback. Phase 4 builds on this.

**Sessions.** Each conversation is a session. Click **Session history** at the top of the panel, or the Claude icon in the Activity Bar, to find old ones. By default, sessions are auto-archived after 14 days without activity, and the docs say Claude Code *"deletes sessions after 30 days by default."*

### VS Code: the CLI in the integrated terminal

Many developers use both at once: the panel for conversation and review, and the CLI for everything else.

- **In VS Code's terminal:** open it with `` Ctrl+` `` and run `claude`. *"The CLI connects automatically"* to the editor.
- **In an external terminal:** run `claude` in the folder open in VS Code, type `/ide`, and select VS Code.
- Once connected, the CLI sees your editor selection and active file. The transcript shows `⧉ Selected N lines from <file>`.

The docs on the difference: *"The VS Code extension and the CLI share your conversation history and Claude Code settings, so you can start a task in one and continue it in the other."* And: *"Some commands and the `!` shell shortcut are available only in the CLI. To use them, run the CLI in VS Code's terminal."* To continue a panel conversation in the CLI, run `claude --resume` in the same folder and pick it.

### The desktop app

**Platforms:** macOS (Intel and Apple Silicon), Windows (x64, and ARM64 on Windows 11), and Linux as a **beta** (apt or `.deb` for Ubuntu and Debian). After installing, launch Claude, sign in and click the **Code** tab. With a claude.ai account, the Code tab needs a **paid** subscription.

What the Code tab adds:

| Feature | How |
| --- | --- |
| **Parallel sessions** | A sidebar lists your sessions; run several at once |
| **Visual diff review with comments** | Click the line counts (e.g. `+12 -1`) in the **Changes** card. Hover a line, click **+**, and comment; Claude responds with a new diff. |
| **Built-in code review** | Type `/code-review`; results come back as cards such as **Apply fixes** |
| **App preview** | Claude can start a dev server and open it in a Browser pane (`Ctrl+Shift+B` / `Cmd+Shift+B`) |
| **Terminal and files** | A terminal pane (`` Ctrl+` ``) and a file pane in the session's folder |
| **Pull request status** | Monitor PRs and fix them, using the GitHub CLI (`gh`) |
| **Cloud sessions** | Sessions that keep running when you close the app |

Permission modes are the same four (Manual, Accept edits, Plan, Auto), chosen from a menu. Note: *"In Desktop, `Shift+Tab` doesn't cycle permission modes as it does in the terminal's interactive mode."*

**Moving between the CLI and Desktop.** Run `/desktop` in a terminal session to *"continue a terminal session in the Desktop app."* It needs a Claude subscription sign-in. API keys and cloud providers aren't supported for the hand-off.

### Choosing an interface

| You want to | Use | Why |
| --- | --- | --- |
| Every feature, scripting, `!` shell mode | **CLI** | The full-featured interface; the base for Phases 6–8 |
| Code in your editor with easy review | **VS Code panel** | Inline diffs, @-mentions, plan review in the editor |
| Both | **CLI in VS Code's terminal** | CLI features plus editor selections and diagnostics |
| Several sessions side by side, visual review, app preview | **Desktop Code tab** | Sidebar sessions, diff comments, Browser pane |
| Work that keeps going after you close the laptop | **Cloud sessions** (Desktop or claude.ai/code) | Runs on Anthropic's infrastructure |

This playbook writes examples for the **CLI**. Wherever a step uses `Shift+Tab` or `!`, remember that the panel and Desktop do it differently.

## Hands-on example

**1. Install the extension and connect it.** In VS Code, open your practice project. Open the Extensions view, search **Claude Code**, install it, then click the Claude icon at the top right of an open file and sign in with **Claude.ai subscription**.

**2. Use your selection as context.** Open a file with a function you know, select the function, and type:

```text
Explain what the selected code does and list any edge cases it doesn't handle.
```

**What you should see:** the prompt box shows how many lines you selected, and Claude answers about exactly that code. You didn't paste anything.

**3. Review an edit as a diff.** Click the mode name at the bottom of the prompt box and choose **Manual**. Then:

```text
Add input validation to the selected function for the edge cases you listed.
Don't change its signature.
```

**What you should see:** a diff opens in the editor. Try **Reject this change** on one hunk and **Accept this change** on another, then click **Yes** in the chat panel. Run `git diff` to confirm only the accepted changes were applied.

**4. Continue the same session in the CLI.** Open the integrated terminal (`` Ctrl+` ``):

```bash
claude --resume
```

Pick the conversation you just had. Then try something only the CLI can do:

```text
! git diff --stat
```

**What you should see:** the same history, now in the terminal, and the `!` command's output shown in the session. Step [1.3](../03-interactive-mode/README.md) explains `!`.

**5. Optional, if you use the desktop app:** from a terminal session, run `/desktop` and look at the **Changes** card. Comment on one line and see Claude respond with a new diff.

## Use cases

| Situation | Best interface |
| --- | --- |
| Reviewing a large multi-file change before committing | VS Code diff view, or Desktop's Changes card with comments |
| Explaining or fixing the code you're looking at right now | VS Code panel with your selection |
| A long investigation with lots of shell work | CLI (in the IDE terminal so it sees your selections) |
| Three features in parallel, each in its own session | Desktop sidebar, or CLI tabs with worktrees (Phase 7) |
| Checking UI changes in a running app | Desktop's Browser pane preview |
| A task you want to keep running after closing your laptop | Cloud session |

## Common mistakes

- **Saving a pending diff in VS Code** → you can accept an edit by accident. **Fix:** leave the diff open and unsaved; decide with **Yes** or **No** in the panel.
- **Expecting `claude` in your terminal after installing only the extension** → `command not found`. **Fix:** install the CLI separately ([1.1](../01-install-and-sign-in/README.md)).
- **Pressing `Shift+Tab` in the panel or Desktop to change mode** → nothing happens. **Fix:** click the mode name in the prompt box (VS Code) or use the mode menu (Desktop).
- **Leaving auto mode on when you're learning** → edits land before you've seen them. **Fix:** use Manual mode while you build trust, so every change is a diff you approve.
- **Sharing more context than you meant to** → Claude sees your open file and selection by default, and the panel can read terminal text that may contain secrets. **Fix:** exclude a selection with its **X**, or turn off **Attach Open File** / **Attach Selection** in settings for sensitive work.

## Senior-engineer tips

- **Use graphical diffs for review, not for driving.** Let Claude work wherever is convenient, but do the final review in a real diff view, one hunk at a time.
- **Run the CLI in the IDE terminal as your default.** You get every CLI feature plus editor context, and you never hit a "not available in the extension" wall.
- **Review plans like design docs.** Commenting inline on a plan in VS Code is the cheapest moment to fix a wrong approach, before any code exists.
- **Remember they share state.** Settings, `CLAUDE.md` and history carry over between the CLI and VS Code. Configure once (Phase 2), and every interface benefits.
- **Don't collect interfaces.** Pick one main setup, learn its shortcuts well, and use the others only when they clearly help.

## Try it yourself

- [ ] Install the VS Code extension (or the JetBrains plugin), sign in, and ask one question about selected code. *(done when: Claude answers about your selection without you pasting it)*
- [ ] In Manual mode, accept one hunk and reject another in the same diff. *(done when: `git diff` shows only the accepted change)*
- [ ] Run `claude` in VS Code's integrated terminal and confirm it picks up your selection. *(done when: you see `⧉ Selected N lines from <file>`)*
- [ ] Start a conversation in the panel and resume it in the CLI with `claude --resume`. *(done when: the CLI shows the panel conversation's history)*

## Check your understanding

1. Does installing the VS Code extension give you the `claude` command in your terminal?
2. How do you change permission mode in the VS Code panel?
3. What's the risk of saving a diff Claude opened in the editor?
4. Name two things only the CLI can do, according to the VS Code docs, and how to get them inside VS Code.
5. How do you move a terminal session into the desktop app?

<details>
<summary>Answers</summary>

1. No. The extension has its own copy for the chat panel, which "doesn't add the `claude` command to your terminal". Install the CLI separately.
2. Click the mode name at the bottom of the prompt box and choose Auto, Manual, Plan or Accept edits.
3. Saving can accept the edit by accident. Leave the diff open and unsaved, then click Yes or No in the chat panel.
4. The `!` shell shortcut and some commands. Run `claude` in VS Code's integrated terminal, which connects to the editor automatically.
5. Run `/desktop` in the terminal session. It needs a Claude subscription sign-in.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `anthropic.claude-code` | The VS Code extension's ID |
| Claude icon (editor, top right) | Open the chat panel |
| `Ctrl+Esc` / `Alt+Y` / `Cmd+Esc` | Focus the Claude input (Linux / Windows / Mac) |
| `@name` | Mention a file or folder |
| `Alt+K` / `Option+K` | Insert a reference to the selected lines |
| `@terminal:<title>` | Share terminal output |
| Mode name in the prompt box | Change permission mode in VS Code |
| **Review Session Changes** | Diff of every file Claude edited this session |
| `/plan <task>` | Start plan mode; the plan opens as a Markdown doc |
| `/ide` | Connect a CLI in an external terminal to VS Code |
| `claude --resume` | Continue a conversation (shared between CLI and extension) |
| `/desktop` | Move a terminal session into the desktop app |

## Sources

**Official docs:**

- [Use Claude Code in VS Code](https://code.claude.com/docs/en/vs-code.md): requirements, install, first conversation
- [Use the VS Code extension](https://code.claude.com/docs/en/vs-code-guide.md): opening Claude, context, permission modes, diffs, plan review, sessions
- [VS Code settings](https://code.claude.com/docs/en/vs-code-settings.md): shortcuts, CLI vs extension, `/ide`, terminal mode
- [Desktop application](https://code.claude.com/docs/en/desktop.md): the Code tab, platforms, diff review, preview, `Shift+Tab` note
- [Overview](https://code.claude.com/docs/en/overview.md): `/desktop` hand-off, paid plan for the Code tab

**Video companion (Udemy):** lectures 69 (Claude Desktop) and 72 (Claude Run in IDE).

---

[⬅ Install and sign in](../01-install-and-sign-in/README.md) · [⬆ Phase 1](../README.md) · [Interactive mode and shortcuts ➡](../03-interactive-mode/README.md)
