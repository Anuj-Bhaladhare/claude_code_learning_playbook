# 2.3 Auto memory

> **Phase 2 · Memory and configuration** · Step 3 of 8
> **Status:** ✅ Written · **Level:** 🟢 Beginner · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Auto memory** is notes Claude writes for itself, based on your corrections and preferences. It's on by default in local sessions.
- It lives at `~/.claude/projects/<project>/memory/`: an index file, `MEMORY.md`, plus topic files. The first **200 lines or 25KB** of `MEMORY.md` load at the start of every session; topic files load when needed.
- It's **per repository and per machine**: worktrees of one repo share it, but it isn't shared with teammates or other machines.
- Say *"remember that we use pnpm"* and Claude saves it to auto memory. Say *"add this to CLAUDE.md"* if the whole team should have it.
- Open `/memory` to turn auto memory on or off and open the memory folder. The notes are plain markdown, so read them and fix or delete wrong ones.

## What it is

**In plain English:** as you work, you correct Claude and tell it your preferences. Auto memory is Claude keeping a notebook about that, so that next session it already knows "this user wants tests run with `-x`" or "the staging database is read-only".

From the official docs: auto memory is *"notes Claude writes itself based on your corrections and preferences."*

| | `CLAUDE.md` ([2.1](../01-claude-md/README.md)) | Auto memory |
| --- | --- | --- |
| **Written by** | You | Claude |
| **Content** | Instructions and rules you chose | Learnings from your corrections and preferences |
| **Shared** | Project file shared through git | Only you, on this machine |
| **Loads** | Whole file at session start | First 200 lines / 25KB of `MEMORY.md` at start; topic files on demand |
| **Best for** | Team agreements | Personal working knowledge Claude picks up |

Claude records four **types** of memory in a `type` field in each file's frontmatter: `user`, `feedback`, `project` and `reference`. It skips anything it can work out from the code, git history or `CLAUDE.md`, and *"Claude doesn't save something every session."*

## Why it matters

Without memory, you repeat yourself. *"No, run only the affected tests."* *"Don't add comments that restate the code."* *"The `legacy/` folder is going away, don't refactor it."* Each correction helps for one session, then it's gone.

You *could* put all of these in `CLAUDE.md`, but many are personal (how *you* like to work) or too small to justify a team-file edit. Auto memory catches them automatically.

The risk is the opposite: memory you never look at. A wrong note ("this project uses Jest", saved before you migrated to Vitest) quietly misleads every future session. Because memory is plain files on your disk, the fix is simple: **review it now and then**, like any notes.

## How it works

### Where it's stored

```text
~/.claude/projects/<project>/memory/
├── MEMORY.md            # index: one line per memory, loaded at session start
├── user_role.md         # example topic file
├── feedback_testing.md  # example topic file
└── ...                  # more topic files, loaded on demand
```

- `<project>` is *"derived from the git repository"*. All worktrees and subdirectories of the same repo **share one memory folder**. Outside git, the project root is used.
- It's **machine-local**: *"Files are not shared across machines or cloud environments."*
- The session clean-up after `cleanupPeriodDays` doesn't delete memory files ([1.5](../../01-install-interfaces-sessions/05-managing-sessions/README.md)).
- You can move it with the `autoMemoryDirectory` setting (an absolute path or one starting with `~/`).

### How it loads and grows

```mermaid
flowchart LR
    C["You correct Claude<br/>or state a preference"] --> S["Claude saves a topic file<br/>+ one line in MEMORY.md"]
    S --> N["Next session:<br/>MEMORY.md (first 200 lines / 25KB) loads"]
    N --> T["Claude opens a topic file<br/>when it's relevant"]
```

- **At session start:** *"the first 200 lines or 25KB of `MEMORY.md`, whichever comes first, load."*
- **Topic files** load on demand, when Claude decides one is relevant.
- **Size control:** when `MEMORY.md` nears the limit, Claude is reminded to shorten it. If it goes over, the write still works, but Claude Code tells Claude to rewrite the index.
- You'll see short notices in the session such as *"Saved 2 memories"* or *"Recalled 2 memories."*
- Each memory file gets a `modified` timestamp in its frontmatter.

### Telling Claude to remember

| You say | Where it goes |
| --- | --- |
| *"Remember: always use pnpm, not npm"* | Auto memory (the docs' example) |
| *"Add this to CLAUDE.md: always use pnpm, not npm"* | Your `CLAUDE.md` (shared with the team, if it's the project file) |

**Rule of thumb:** if a teammate would need it too, it belongs in `CLAUDE.md`. If it's about how *you* work, or Claude is still learning it, auto memory is fine. When a memory turns out to be a team fact, move it.

### Turning it on and off

| How | Effect |
| --- | --- |
| `/memory` → toggle | Saves `autoMemoryEnabled` to `~/.claude/settings.json` (all projects) |
| `"autoMemoryEnabled": false` in the project's settings file | Off for this project |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` | Off via environment variable |

Auto memory is on by default in local sessions. When might you turn it off? For a sensitive client project where you don't want notes stored, or for a short throwaway experiment.

### The `/memory` command

`/memory`:
- lists your `CLAUDE.md`, `CLAUDE.local.md` and other memory file locations across user and project scopes, including files that don't exist yet (selecting one creates it);
- opens the file you pick in your editor;
- lets you **toggle auto memory** and **open the auto memory folder**.

## Hands-on example

Use your practice project.

**1. Check the starting state.**

```text
/memory
```

Confirm auto memory is on and open the auto memory folder. It may be empty for a new project.

**2. Correct Claude, and ask it to remember.** Give a small task, then correct it with a real preference of yours:

```text
List the test files in this project.
```

```text
Remember for this project: when I ask about tests, also tell me the exact command to run
each one on its own.
```

**What you should see:** a short notice that a memory was saved (the docs' example wording is *"Saved 2 memories"*).

**3. Look at the files.** From your shell:

```bash
ls ~/.claude/projects/
ls ~/.claude/projects/*/memory/ 2>/dev/null
```

Find your project's folder. Open `MEMORY.md` and the new topic file. Notice the frontmatter (`type`, `modified`) and the one-line index entry.

**4. Test it in a new session.** Exit, start `claude` again, and ask:

```text
What test files are there?
```

**What you should see:** the answer includes run commands, without you asking, because the memory loaded.

**5. Edit one note** (the syllabus exercise). Open a memory file, make the wording more precise or fix something wrong, and save. Or delete a memory you don't want, and remove its line from `MEMORY.md`.

**6. Promote a team fact.** If any memory is something your whole team should know, move it:

```text
Move the memory about <topic> into CLAUDE.md and delete it from auto memory.
```

## Use cases

| Situation | What auto memory does |
| --- | --- |
| You keep telling Claude your preferred test flags | Saves it once; future sessions follow it |
| You told Claude the staging DB is read-only | Saves a `reference`/`project` note it can recall |
| You work in several worktrees of one repo | All of them share the same memory |
| A memory is wrong after a migration | You edit or delete the file |
| A preference turns out to be a team standard | Move it to `CLAUDE.md` |
| A confidential client project | Turn auto memory off for that project |

## Common mistakes

- **Never looking at memory** → stale or wrong notes mislead future sessions. **Fix:** open `/memory` → the auto memory folder every week or two, and edit or delete.
- **Using auto memory for team rules** → only you (on this machine) get them. **Fix:** team rules go in `CLAUDE.md`.
- **Expecting memory on another machine or in a cloud session** → it's machine-local. **Fix:** put anything you need everywhere in `CLAUDE.md` or `~/.claude/CLAUDE.md`, and sync those your own way.
- **Assuming Claude saves everything** → it skips what it can derive from code, git or `CLAUDE.md`, and doesn't save every session. **Fix:** say "remember …" explicitly when something matters.
- **Storing secrets in memory** → memory files are plaintext on disk. **Fix:** never ask Claude to remember passwords, tokens or keys.

## Senior-engineer tips

- **Treat memory as a draft of `CLAUDE.md`.** Things Claude learns repeatedly are candidates for the team file. Review memory and promote the good ones.
- **Prefer precise memories.** "Run `pytest -x tests/unit` for quick checks" is useful; "user likes fast tests" isn't. Edit vague notes into precise ones.
- **Keep the index short.** Only the first 200 lines or 25KB of `MEMORY.md` load. A tidy index means important notes are actually seen.
- **Know what's on disk.** Memory and transcripts are plaintext in `~/.claude/`. On shared or managed machines, decide deliberately whether auto memory should be on.
- **Correct with reasons.** "Don't mock the database here, because the integration tests caught a real bug that mocks hid" makes a better memory than "don't mock".

## Try it yourself

- [ ] Open `/memory`, see what auto memory saved after a few sessions, and edit one note (the syllabus exercise for this phase). *(done when: you've changed or deleted at least one memory file)*
- [ ] Ask Claude to remember one personal preference, and confirm it in a new session. *(done when: Claude follows it without being told)*
- [ ] Find your project's memory folder from the shell and read `MEMORY.md`. *(done when: you can explain what each index line points to)*
- [ ] Promote one memory to `CLAUDE.md`, or decide none qualifies and write down why. *(done when: decision recorded in `NOTES.md`)*

## Check your understanding

1. Who writes auto memory, and who writes `CLAUDE.md`?
2. Where is auto memory stored, and what loads at the start of a session?
3. Do two git worktrees of the same repo share auto memory? Does a teammate's machine?
4. You say "remember to use pnpm". Where does that go? How would you put it somewhere the team shares?
5. How do you turn auto memory off for one project only?

<details>
<summary>Answers</summary>

1. Claude writes auto memory (from your corrections and preferences); you write `CLAUDE.md`.
2. `~/.claude/projects/<project>/memory/`. The first 200 lines or 25KB of `MEMORY.md` load at session start; topic files load on demand.
3. Worktrees of the same repo share one memory folder. A teammate's machine doesn't: memory is machine-local.
4. Auto memory. Say "add this to CLAUDE.md" (the project file, committed to git) to share it.
5. Set `"autoMemoryEnabled": false` in that project's settings file.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `~/.claude/projects/<project>/memory/` | Auto memory folder (per repo, per machine) |
| `MEMORY.md` | Index; first 200 lines / 25KB load at session start |
| Topic files | One memory each; loaded on demand |
| `type` frontmatter | `user`, `feedback`, `project` or `reference` |
| "Remember …" | Save to auto memory |
| "Add this to CLAUDE.md" | Save to `CLAUDE.md` instead |
| `/memory` | Toggle auto memory, open the folder, edit memory files |
| `autoMemoryEnabled` | Setting to turn auto memory on or off |
| `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` | Turn it off via the environment |
| `autoMemoryDirectory` | Store memory somewhere else |

## Sources

**Official docs:**

- [How Claude remembers your project](https://code.claude.com/docs/en/memory.md): `CLAUDE.md` vs auto memory, enabling, storage, how it works, auditing, `/memory`
- [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory.md): memory files and the clean-up sweep
- [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works.md): what auto memory loads at session start

**Video companion (Udemy):** no dedicated lecture. The AI fundamentals lectures (119–129) cover memory in general.

---

[⬅ Imports, scoped rules and local files](../02-imports-rules-and-local-files/README.md) · [⬆ Phase 2](../README.md) · [The .claude directory ➡](../04-the-claude-directory/README.md)
