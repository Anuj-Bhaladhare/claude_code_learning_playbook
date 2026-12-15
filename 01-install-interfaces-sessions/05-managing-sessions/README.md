# 1.5 Managing sessions

> **Phase 1 · Install, interfaces and sessions** · Step 5 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **session** is one saved conversation, tied to the folder you started it in. It's stored locally, so you can close the terminal and pick it up later.
- `claude --continue` (`-c`) reopens the **most recent** session in this folder. `claude --resume` (`-r`) opens a **picker**; `claude --resume <name>` jumps straight to a named session.
- **Name your sessions** with `/rename auth-fix` (or `claude -n auth-fix` at startup). Names make resuming easy when you have several tasks going.
- **Branch** a session with `/branch` (or `--fork-session`) to try a different approach. The original stays untouched.
- Sessions are kept for **30 days by default** (`cleanupPeriodDays`). Don't open the same session in two terminals at once; fork it instead.

## What it is

**In plain English:** every time you work with Claude Code, it writes the whole conversation to a file on your machine. That saved conversation is a session. Managing sessions means **finding, naming, continuing and copying** them, so you don't lose work and don't mix unrelated tasks.

You met sessions in [0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md): each one has its own context window, and a new session starts fresh. This step is about the controls.

| Term | Meaning |
| --- | --- |
| **Resume** | Reopen a saved session and keep adding to it (same session ID) |
| **Continue** | Resume the most recent session in the current folder |
| **Session picker** | The interactive list that `/resume` or `claude --resume` opens |
| **Branch / fork** | Copy a session's history into a *new* session, leaving the original as it was |
| **Transcript** | The stored file for a session: `~/.claude/projects/<project>/<session-id>.jsonl` |

## Why it matters

Real work doesn't fit in one sitting. You're halfway through an auth refactor when a production bug comes in. Without session habits, you either pile the bug fix into the refactor session (mixing two tasks in one context, which costs more and confuses both) or you close the terminal and lose your place.

With session habits, it's routine: `/rename auth-refactor`, then `/clear` and fix the bug in a fresh session, then `claude --resume auth-refactor` the next morning. Every task keeps its own clean context, and nothing gets lost.

Branching also lets you **experiment safely**. Not sure whether to use streaming or polling? Branch the session, try one, and come back to the original if it doesn't work.

## How it works

### Ways to resume

From the Manage sessions docs:

| Command | What it does |
| --- | --- |
| `claude --continue` (`-c`) | "Reopens the most recent session in the current directory" |
| `claude --resume` (`-r`) | Opens the session picker |
| `claude --resume <name>` | Resumes the named session directly |
| `claude --resume <session-id>` | Resumes the session with that ID (works from any directory) |
| `/resume` | Switches to a different session from inside a session |

If a name matches more than one session, `claude --resume <name>` opens the picker with the name filled in.

### What resuming brings back, and what it doesn't

A resumed session restores:
- the conversation history;
- the model and the permission mode;
- an active goal and session-scoped scheduled tasks.

It does **not** restore background Bash tasks. And some startup flags must be passed again, such as `--add-dir`, `--mcp-config`, `--settings` and `--allowedTools`. For example:

```bash
claude --continue --add-dir ../shared
```

### Naming sessions

Unnamed sessions get a default display name (the folder name plus a short suffix, like `my-app-3f`) and, after your first prompt, a generated title that summarises it. A name you choose is much easier to find:

| When | How |
| --- | --- |
| At startup | `claude -n auth-refactor` |
| During a session | `/rename auth-refactor` (the name also shows on the prompt bar) |
| In the picker | Highlight a session and press `Ctrl+R` |
| When clearing | `/clear auth-refactor` names the session you're **leaving**; the new one starts unnamed |

Then come back with:

```bash
claude --resume auth-refactor
```

### The session picker

`/resume` or `claude --resume` (with no argument) opens it. By default it shows sessions from the current worktree.

| Key | Action |
| --- | --- |
| `↑` / `↓` (or `k` / `j`) | Move |
| `Enter` | Resume the highlighted session |
| `Space` | Preview it |
| `Ctrl+R` | Rename it |
| `/` or start typing | Search |
| `Ctrl+B` | Only sessions from the current git branch (press again for all) |
| `Ctrl+W` | Sessions from all worktrees of this repo |
| `Ctrl+A` | Sessions from all projects on this machine |
| `Esc` | Exit the picker or search |

Each row shows the session's name, or else its generated title, a summary or one of your prompts. Sessions started with `claude -p` don't appear in the picker; resume those by ID.

### Branching a session

```mermaid
flowchart LR
    A[Session: payment-api] --> B[You: /branch try-streaming]
    B --> C[Original session<br/>unchanged, still resumable]
    B --> D[New session: try-streaming<br/>same history up to here]
```

- `/branch` with an optional name, e.g. `/branch try-streaming-approach`. Without a name, it's named after the first prompt.
- From the shell: `claude --continue --fork-session` or `claude --resume <name> --fork-session`.
- The copy includes the conversation up to that point. The original stays on disk, and you go back to it with `/resume`.
- "Allow for this session" permission grants carry over within the same process. With `--fork-session` in a new process, you approve again.

### `/clear` and sessions

`/clear` starts **a new session** with empty context. The old one isn't deleted; it's saved and you can return to it with `/resume`, or from the rewind menu's "previous session" entry. That's why `/clear` is free and safe to use between tasks.

### Sessions, directories and branches

- A session belongs to the **directory** you started it in. Run `claude --continue` from the same folder.
- Switching **git branches** doesn't create a new session: Claude sees the new branch's files, but the conversation stays the same ([0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md)). For separate tasks, use separate sessions, and for parallel work use worktrees (Phase 7).
- **Don't open one session in two places at once.** The docs: *"If you resume the same session in two terminals [...] both write to one transcript. When you resume that session later, messages from one of them can be missing."* If you want two, add `--fork-session` to each.

### Storage, retention and export

| Topic | Detail |
| --- | --- |
| **Where** | `~/.claude/projects/<project>/<session-id>.jsonl`, where `<project>` is your working directory path with non-alphanumeric characters replaced by `-` |
| **How long** | **30 days** by default; change it with the `cleanupPeriodDays` setting |
| **Delete sooner** | `claude purge` deletes a project's transcripts and related state |
| **Export** | `/export` copies the conversation to the clipboard or saves it as a plain-text file; `/export <filename>` skips the menu |
| **Don't parse the files** | The docs say the transcript format is internal and may change. Use `/export` or the scripting interfaces instead. |

Transcripts contain everything in the session, including file contents Claude read. Treat `~/.claude/projects/` as sensitive.

## Hands-on example

Use your practice project (or `~/loop-demo`).

**1. Start a named session.**

```bash
claude -n readme-review
```

```text
Read the README and list three things that are missing or out of date. Don't change anything.
```

**2. Leave and continue.** Exit with `/exit`, then:

```bash
claude --continue
```

**What you should see:** the same conversation, with the prompt bar showing `readme-review`. Ask *"what was the second missing thing?"* to confirm Claude remembers.

**3. Branch to try an alternative.**

```text
/branch readme-rewrite
```

```text
Rewrite the README's first section to fix the first missing thing. Show me the diff.
```

**4. Go back to the original.** Run `/resume`, find `readme-review` and press `Enter`.

**What you should see:** the original conversation, without the rewrite request. Both sessions are listed in the picker, so try `Space` to preview one.

**5. Clear between tasks, and name what you leave.**

```text
/clear readme-review-done
```

**6. Resume by name from the shell.** Exit, then:

```bash
claude --resume readme-rewrite
```

Clean up afterwards with `git checkout .` if the rewrite touched files.

## Use cases

| Situation | What to do |
| --- | --- |
| Continue yesterday's task | `claude --continue` (if it was the last one here) or `claude --resume <name>` |
| An interruption mid-task | `/rename <task>`, then `/clear` for the interruption; resume later by name |
| Two possible approaches | `/branch <approach-b>`; compare; return with `/resume` |
| You're working on several tasks | Name every session; use the picker's search and `Ctrl+B` (current branch) filter |
| Sharing a session's reasoning with a teammate | `/export <filename>` |
| A sensitive project you don't want stored for a month | Lower `cleanupPeriodDays`, or `claude purge` when done |

## Common mistakes

- **One giant session for everything** → every turn re-sends old, unrelated history; costs rise and focus drops. **Fix:** one task, one session; `/clear` between tasks.
- **Never naming sessions** → a picker full of similar generated titles. **Fix:** `/rename` as soon as a task has a clear shape.
- **Resuming the same session in two terminals** → one terminal's messages can go missing from the transcript. **Fix:** use `--fork-session` for the second one.
- **Expecting a resumed session to restore everything** → background tasks and some flags (`--add-dir`, `--mcp-config`) are gone. **Fix:** pass those flags again; restart background servers.
- **Running `claude --continue` from a different folder** → it finds another project's latest session, or none. **Fix:** `cd` to the project first, or resume by session ID.

## Senior-engineer tips

- **Match sessions to branches.** One feature, one git branch, one named session (Phase 4 makes this the standard loop). Name the session after the branch.
- **Branch before a risky experiment, not after.** It's cheaper to fork early than to untangle a session that went two directions.
- **Treat `/clear` as free.** The old session is saved. There's no reason to keep an unrelated conversation alive "just in case".
- **Remember sessions are local and sensitive.** Transcripts contain what Claude read. Don't sync `~/.claude/projects/` to shared drives, and use `claude purge` for sensitive projects.
- **Prefer `/export` to scraping transcripts.** The file format is internal; exports and the scripting interfaces are the stable ways to get data out.

## Try it yourself

- [ ] Name a session, close the terminal, and resume it by name (the syllabus exercise for this phase). *(done when: `claude --resume <name>` reopens it)*
- [ ] Use `/branch` to try two approaches to one small change, then return to the original. *(done when: both sessions appear in the picker)*
- [ ] Use the picker's `Space` preview and `Ctrl+B` branch filter. *(done when: you've found a session without opening it)*
- [ ] Export one session with `/export notes.txt` and read it. *(done when: you've confirmed what a transcript contains)*

## Check your understanding

1. What's the difference between `claude --continue` and `claude --resume`?
2. How do you name a session at startup, and during a session?
3. What does `/branch` do to the original session?
4. What can go wrong if you open the same session in two terminals, and what should you do instead?
5. How long are sessions kept by default, and which setting changes it?

<details>
<summary>Answers</summary>

1. `--continue` reopens the most recent session in the current directory. `--resume` opens the picker, or resumes a specific session if you pass a name or ID.
2. `claude -n <name>` at startup; `/rename <name>` during a session.
3. Nothing: the original stays unchanged and resumable. The branch is a new session with a copy of the history up to that point.
4. Both write to one transcript, and messages from one of them can be missing later. Add `--fork-session` so each gets its own session.
5. 30 days by default; change it with `cleanupPeriodDays`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `claude -c` / `--continue` | Most recent session in this folder |
| `claude -r` / `--resume` | Session picker |
| `claude --resume <name or id>` | Resume a specific session |
| `claude -n <name>` | Start a named session |
| `/rename <name>` | Name the current session |
| `/resume` | Switch session from inside one |
| `/branch [name]` | Copy the session into a new one to try another direction |
| `--fork-session` | Fork when resuming from the shell |
| `/clear [name]` | New empty session; optionally name the one you leave |
| `/export [filename]` | Save the conversation as text |
| `claude purge` | Delete a project's transcripts |
| `cleanupPeriodDays` | Retention setting (default 30 days) |
| `~/.claude/projects/` | Where transcripts live |

## Sources

**Official docs:**

- [Manage sessions](https://code.claude.com/docs/en/sessions.md): resume entry points, what's restored, naming, the picker, branching, `/clear`, storage, retention, export
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): sessions are independent; sessions across branches
- [Commands](https://code.claude.com/docs/en/commands.md): `/resume`, `/rename`, `/branch`, `/export`

**Video companion (Udemy):** lecture 75 (Managing Sessions, Compact, and Rewind Commands).

---

[⬅ Slash commands](../04-slash-commands/README.md) · [⬆ Phase 1](../README.md) · [Checkpointing and rewind ➡](../06-checkpointing-and-rewind/README.md)
