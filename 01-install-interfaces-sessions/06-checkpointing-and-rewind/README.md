# 1.6 Checkpointing and rewind

> **Phase 1 · Install, interfaces and sessions** · Step 6 of 7
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Every prompt you send creates a checkpoint**: a snapshot of the files Claude edits with its own file tools from that point on.
- Open the rewind menu with `Esc` `Esc` (on an empty prompt) or `/rewind` (alias `/undo`). Choose to restore **code**, **conversation**, or **both**, or to **summarise** part of the conversation.
- Checkpoints **don't track** files changed only by Bash commands, edits by most subagents, or anything outside your files: databases, deployments, API calls.
- Checkpoints are for quick undo inside a session. They're **not a replacement for git**: commit often.
- Because undo is cheap, you can let Claude try the bold approach first and rewind if it doesn't work.

## What it is

**In plain English:** checkpoints are Claude Code's undo history. Before each of your prompts, Claude Code notes the state of the files it might touch. If an attempt goes wrong, you rewind to before that prompt, and your files and/or the conversation go back to how they were.

From the official docs:

> "Every prompt you send that starts a turn creates a new checkpoint."

| Term | Meaning |
| --- | --- |
| **Checkpoint** | A restore point at each prompt that starts a turn; it covers files Claude edits with its file editing tools |
| **Rewind** | Go back to a checkpoint: restore code, conversation or both |
| **Summarize** | Compress part of the conversation into a summary (no files change) |

Key facts:
- Claude Code keeps snapshots for the **100 most recent checkpoints** per session.
- Checkpoints persist with the conversation, so `/rewind` works after you resume a session ([1.5](../05-managing-sessions/README.md)).
- Snapshots are cleaned up with the session, by default about 30 days after the session last saved one (`cleanupPeriodDays`).

## Why it matters

Without a cheap undo, every request to an agent feels risky. You start dictating small steps (the anti-pattern from [0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md)), approving each edit nervously, and avoiding the ambitious attempt that might have worked.

With checkpoints, the Best practices page says it plainly: rewinding *"makes it low-risk to try the bolder approach first and rewind if it doesn't work out."* Ask for the big refactor; if the result is a mess, rewind in seconds and try a different prompt.

But you need to know exactly where the safety net ends. A developer who believes "I can always rewind" and lets Claude run a migration against the dev database will find that the rewind brings the files back but **not the data**. Knowing the limits is as important as knowing the feature.

## How it works

### Opening the rewind menu

| Method | Notes |
| --- | --- |
| `Esc` `Esc` | Only on an **empty** prompt. With text in the input, double `Esc` clears the text instead. In vim mode, press it from NORMAL mode. |
| `/rewind` | Aliases: `/undo`, `/checkpoint` |
| VS Code panel | Hover over a message and click its curved-arrow button ([1.2](../02-vs-code-and-desktop/README.md)) |

You get a list of your earlier prompts. Pick the point you want to go back to.

### The rewind options

After you pick a prompt, choose what to do (labels from the docs):

| Option | Code | Conversation | Use it when |
| --- | --- | --- | --- |
| **Restore code and conversation** | Back to that point | Back to that point | The whole attempt was wrong; start that step again |
| **Restore conversation** | Kept as it is now | Back to that point | The code is fine, but the conversation went off track |
| **Restore code** | Back to that point | Kept | The edits were wrong, but the discussion is useful context ("that didn't work because…") |
| **Summarize from here** | Unchanged | From this point on becomes a summary | A long, verbose stretch (e.g. debugging) is taking up space |
| **Summarize up to here** | Unchanged | Everything before this point becomes a summary | Old history is taking space, but recent messages matter |
| **Never mind** | Unchanged | Unchanged | You changed your mind |

Details from the docs:
- The two code-restore options appear only if that checkpoint has file changes.
- After a restore (or **Summarize from here**), your original prompt comes back into the input, ready to edit and resend.
- To guide a summary, highlight a Summarize option, type in the **add context (optional)** row, and press `Enter`. Summarising never changes files on disk.
- After a `/clear`, the menu has an entry at the top to go back into the previous session.

**Restore code vs Restore conversation, visually:**

```mermaid
flowchart TD
    P1["Prompt 1: add caching"] --> P2["Prompt 2: make it use Redis"] --> P3["Prompt 3: fix the tests"]
    P3 --> R{"Rewind to before Prompt 2"}
    R -->|Restore code| C["Files: as after Prompt 1<br/>Conversation: all 3 prompts kept"]
    R -->|Restore conversation| V["Files: as after Prompt 3<br/>Conversation: only Prompt 1"]
    R -->|Restore both| B["Files and conversation:<br/>as after Prompt 1"]
```

### What checkpoints do NOT cover

This is the most important part. From the docs' "Limitations" section:

| Not covered | What the docs say | What to do instead |
| --- | --- | --- |
| **Bash command changes** | "A file that only Bash commands changed isn't tracked and stays as it is." This includes `sed`, `mv`, `rm`, code generators, formatters run through Bash. | "To revert it, use version control, such as Git." |
| **Subagent edits** | Rewinding restores only files Claude had already edited in your conversation; a subagent's edits to other files stay. (Foreground forked skills are restored as usual.) | Commit before delegating to subagents |
| **External changes** | "Restoring code can discard changes you or another session made to that file after the selected checkpoint." | "Commit or copy the file yourself before you restore." |
| **Symlinks and hard links** | Skipped, with the warning `Restored the code, but skipped N files` | Use git |
| **Messages sent mid-turn** | A queued message may be marked **No code restore**: it has no checkpoint of its own | Rewind to the prompt before it |
| **Remote actions** | From [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): "Actions that affect remote systems (databases, APIs, deployments) can't be checkpointed." | Control those with permissions (Phase 2) |

One more surprise: *"Rewound messages can return if you exit before your next prompt."* To remove them for good, rewind with **Restore conversation** and send a prompt before exiting.

### Checkpoints and git

> "Checkpoints are designed for quick, session-level recovery. For permanent version history and collaboration, continue using version control, such as Git, for commits, branches, and long-term history."

| | Checkpoints | Git |
| --- | --- | --- |
| Scope | One session's file edits by Claude's file tools | Everything in the repo |
| Granularity | Every prompt, automatically | When you commit |
| Covers Bash changes | No | Yes |
| Lifetime | About 30 days, the last 100 per session | Permanent |
| Shared with the team | No | Yes |
| Best for | "Undo that last attempt" | "Keep this", history, review, collaboration |

**The working habit:** commit whenever something works. Use checkpoints to undo within the gaps between commits.

## Hands-on example

Use your `~/loop-demo` copy. Start clean and commit:

```bash
cd ~/loop-demo
git checkout . && git clean -fd
git add -A && git commit -qm "clean start" --allow-empty
claude
```

**1. A bold change, then rewind it.**

```text
Rewrite text_utils.py to use a TextUtils class with static methods instead of plain functions,
and update the tests to match.
```

Look at the result with `! git diff --stat`. Now undo it: press `Esc` `Esc` on an empty prompt, pick that prompt, and choose **Restore code and conversation**.

**What you should see:** the files are back to the clean state (`! git status` shows nothing to commit), and your prompt is back in the input, ready to edit.

**2. Restore code but keep the conversation.**

```text
Add type hints to every function in text_utils.py.
```

Then rewind to that prompt and choose **Restore code**. Ask:

```text
What did you change in your last edit, and why?
```

**What you should see:** Claude still remembers the conversation, but the files are unchanged (`! git diff` is empty).

**3. See the limit: Bash changes aren't tracked.**

```text
Use a single sed command in Bash (not your edit tool) to replace "Small text helpers" with
"Text helpers" in text_utils.py.
```

Now rewind to that prompt and choose **Restore code**.

**What you should see:** the change is **still there**, because only Bash touched the file. Run `! git diff` to see it, then `! git checkout text_utils.py` to undo it with git. That's exactly why you commit.

## Use cases

From the docs' "Common use cases", with examples:

| Use case | Example |
| --- | --- |
| **Exploring alternatives** | Try a class-based design; rewind; try a functional one; keep the better one |
| **Recovering from mistakes** | Claude refactored files you didn't ask it to touch: **Restore code** to before that prompt |
| **Iterating on features** | Rewind to before a UI change and re-prompt with what you learned from the first attempt |
| **Freeing context space** | A long debugging session found the cause: **Summarize from here** at the start of the debugging |

## Common mistakes

- **Treating rewind as a full undo** → files changed by `sed`, `npm run format` or a code generator stay changed, and remote effects (a migration, a deploy) stay done. **Fix:** commit before risky work; keep production credentials away from your dev session.
- **Rewinding over your own edits** → "restoring code can discard changes you or another session made to that file". **Fix:** commit or copy your own work before restoring.
- **Pressing `Esc` `Esc` with text in the input** → it clears your draft instead of opening the menu. **Fix:** clear the input first, or use `/rewind`.
- **Arguing with a bad attempt instead of rewinding** → the conversation fills with failed tries. **Fix:** rewind with **Restore code and conversation**, then re-prompt with what you learned.
- **Never committing because "I can rewind"** → checkpoints expire, don't cover Bash, and aren't shared. **Fix:** git for anything you want to keep.

## Senior-engineer tips

- **Commit at every green state.** Checkpoints cover the small steps between commits; git covers everything else.
- **Prefer rewind-and-reprompt over correction.** It's the practical form of the "after two failed corrections, start fresh" rule from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md): you keep what you learned, without the failed attempt in the context.
- **Know which changes go through Bash in your project.** Formatters, generators and migrations often do. Those need git, not rewind.
- **Use "Restore code" for learning.** Keeping the conversation while reverting files lets Claude explain what went wrong, which makes your next prompt better.
- **Remote actions are where real damage happens.** Checkpoints protect your files. Permissions and deny rules (Phase 2) protect everything else.

## Try it yourself

- [ ] Make a risky change and undo it with `/rewind` (the syllabus exercise for this phase). *(done when: `git status` is clean after the rewind)*
- [ ] Try **Restore code** and **Restore conversation** once each, and write down the difference in your own words. *(done when: you can predict what each does)*
- [ ] Reproduce the Bash limitation from the hands-on example. *(done when: you've seen a rewind leave a Bash change in place and fixed it with git)*
- [ ] List the commands in your practice project that change files through Bash (formatters, generators, migrations). *(done when: the list is in your `NOTES.md`)*

## Check your understanding

1. When is a checkpoint created?
2. How do you open the rewind menu? What happens if you press `Esc` `Esc` with text in the input?
3. What's the difference between **Restore code** and **Restore conversation**?
4. Claude ran `npm run format` through Bash and you rewind to before it. Are the formatting changes undone?
5. Why aren't checkpoints a replacement for git? Give two reasons.

<details>
<summary>Answers</summary>

1. Every prompt you send that starts a turn creates one.
2. `Esc` `Esc` on an empty prompt, or `/rewind` (alias `/undo`). With text in the input, double `Esc` clears the text instead.
3. **Restore code** reverts the files and keeps the conversation. **Restore conversation** rewinds the messages and keeps the current files.
4. No. Files changed only by Bash commands aren't tracked. Use git to revert them.
5. Any two: they don't cover Bash changes or remote actions; they're local to one session and not shared; they expire (about 30 days; the last 100 per session); they have no branches or history for collaboration.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `Esc` `Esc` (empty prompt) | Open the rewind menu |
| `/rewind` (`/undo`, `/checkpoint`) | Open the rewind menu |
| **Restore code and conversation** | Revert both |
| **Restore conversation** | Rewind messages; keep files |
| **Restore code** | Revert files; keep messages |
| **Summarize from here / up to here** | Compress part of the conversation; files unchanged |
| **Never mind** | Cancel |
| 100 | Most recent checkpoints kept per session |
| `cleanupPeriodDays` | How long sessions and snapshots are kept (default 30 days) |
| Not tracked | Bash changes, most subagent edits, external edits, symlinks, remote actions |

## Sources

**Official docs:**

- [Checkpointing](https://code.claude.com/docs/en/checkpointing.md): how checkpoints work, rewind options, limitations, use cases, git relationship
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): remote actions can't be checkpointed
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "low-risk to try the bolder approach first"
- [Commands](https://code.claude.com/docs/en/commands.md): `/rewind` and its aliases

**Video companion (Udemy):** lecture 75 (Managing Sessions, Compact, and Rewind Commands).

---

[⬅ Managing sessions](../05-managing-sessions/README.md) · [⬆ Phase 1](../README.md) · [Terminal setup and troubleshooting ➡](../07-terminal-setup-and-troubleshooting/README.md)
