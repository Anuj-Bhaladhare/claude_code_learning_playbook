# 7.3 Parallel sessions with worktrees

> **Phase 7 · Parallel agents** · Step 3 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~13 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **git worktree** is a second working folder for the same repository, with its own files and branch but shared history. Two Claude sessions in two worktrees can't overwrite each other's edits.
- `claude --worktree <name>` (or `-w`) creates `.claude/worktrees/<name>/` on a new branch `worktree-<name>`, and starts Claude there. Run it again with another name in a second terminal for a second isolated session.
- A worktree is a **fresh checkout**: install dependencies there, and list gitignored files such as `.env` in **`.worktreeinclude`** so they're copied in.
- On exit, Claude Code checks for work. A clean unnamed worktree is removed automatically; one with changes prompts you to **keep or remove**. Removing deletes the branch too, and **gitignored files don't count as work**.
- Merge the way you always do: push the branch, open a PR, review, merge ([Phase 5](../../05-review-prs-and-security/README.md)). Add `.claude/worktrees/` to `.gitignore`.

## What it is

In plain words: normally one repository has one working folder, and only one branch is checked out in it. If two Claude sessions work in the same folder, they edit the same files, and one session's half-finished change breaks the other's tests.

A worktree gives each session its own folder. The docs: *"A git worktree is a separate working directory with its own files and branch, sharing the same repository history and remote as your main checkout. Running each Claude Code session in its own worktree gives it a separate copy of the files to edit, so one session can build a feature while a second fixes a bug."*

Terms:

- **Main checkout:** your normal repository folder.
- **Worktree:** an extra folder linked to the same `.git` history, on its own branch.
- **Isolated session:** a Claude session started in a worktree. Claude Code blocks its edits to the main checkout.

Worktrees are the tool for sessions **you run yourself**. Agent view sessions ([7.4](../04-agent-view/README.md)) and `/batch` ([7.6](../06-workflows-and-batch/README.md)) create them for you automatically.

## Why it matters

A developer ran two Claude sessions in one folder: one adding CSV export, one fixing a timezone bug. The export session added a half-finished import to `reports.ts`. The bugfix session ran the tests, saw them fail on that import, and "fixed" it by deleting the export code. Neither session did anything wrong by its own logic. They just shared a desk.

With worktrees, each session has its own desk. Each runs its own tests on its own changes, and you merge two clean branches.

## How it works

```mermaid
flowchart LR
    G[(.git history)] --- M[Main checkout<br/>branch: main]
    G --- A[.claude/worktrees/csv-export<br/>branch: worktree-csv-export]
    G --- B[.claude/worktrees/tz-fix<br/>branch: worktree-tz-fix]
    A --> S1[Claude session 1]
    B --> S2[Claude session 2]
```

### Starting a worktree session

```bash
claude --worktree feature-auth
```

- The worktree goes in `.claude/worktrees/feature-auth/`, on a new branch `worktree-feature-auth`.
- Omit the name and Claude generates one, such as `bright-running-fox`.
- If a worktree with that name already exists, Claude Code **opens it** instead of creating a new one.
- Interactive runs need workspace trust: run `claude` once in the repo first if you never have.
- You can also ask mid-session: *"work in a worktree"*. Claude creates one with its `EnterWorktree` tool.

Add this to `.gitignore` so worktree contents don't show up as untracked files:

```text
.claude/worktrees/
```

### Which commit it starts from

The `worktree.baseRef` setting:

| Value | Branches from | Use when |
| --- | --- | --- |
| `"fresh"` (default) | The default branch on the remote, usually `main` | Starting new, independent work |
| `"head"` | Your current local `HEAD` | Continuing from unpushed commits or a feature branch |

```json
{
  "worktree": {
    "baseRef": "head"
  }
}
```

You can't set it to a branch name. To start from a pull request, pass its number: `claude --worktree "#1234"` (quoted so the shell doesn't treat `#` as a comment). That creates `.claude/worktrees/pr-1234`.

### Setting up the environment: `.worktreeinclude`

A worktree contains only **tracked** files. Your `node_modules`, `.env` and local config aren't there.

- **Dependencies:** install them in the worktree (`pnpm install`), or ask Claude to.
- **Gitignored config:** add a `.worktreeinclude` file at the project root. It uses `.gitignore` syntax:

  ```text
  .env
  .env.local
  config/secrets.json
  ```

  *"Only files that match a pattern and are also gitignored are copied, so tracked files are never duplicated."* It applies to every worktree Claude Code creates: `--worktree`, subagent worktrees and desktop parallel sessions.

### Isolation: what's enforced

While a session is isolated, Claude Code **blocks**:

- `Edit`, `Write` or `NotebookEdit` on a path in the main checkout.
- Shell commands whose working directory is the main checkout (or can't be verified to be outside it).
- Git commands redirected into the main checkout (`git -C`, `--git-dir`, `GIT_DIR`, or a `cd`).

The docs are clear about the limit: commands can still reach the main checkout *without* git, for example `cp` or a shell redirect. Your permissions and sandbox still apply ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md), [2.8](../../02-memory-and-configuration/08-sandboxing/README.md)).

### Cleaning up on exit

When you exit an interactive worktree session, Claude Code checks for work: changed or untracked files, new commits, uncommitted work in submodules.

| State | What happens |
| --- | --- |
| Clean, unnamed session | Worktree and branch removed automatically |
| Clean, named session | You're asked first, so you can keep it |
| Has work | You choose: **keep** (folder and branch stay) or **remove** (both deleted, with the work) |
| Another session is using it | Kept, even if you choose removal |

The warning that matters: *"Your gitignored files, such as `.env`, don't count, so you can lose them at exit. Copy out files you need before exiting."*

`claude -p --worktree` runs have no exit prompt, so their worktrees stay. Remove them with `git worktree remove` (run `git worktree unlock` first if git refuses because it's locked).

**To come back later:** `claude --worktree <name> --resume <session-id>`, using the session ID printed when you exited.

**Reusing a name after `git worktree remove`:** Claude Code overwrites the `worktree-<name>` branch *without checking for unmerged commits*. Push or merge first.

### Merging back

A worktree branch is a normal git branch. Finish it the usual way:

1. In the worktree session, commit (or let `/ship` do it, [5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)).
2. Push and open a PR.
3. Review (`/code-review`, [5.1](../../05-review-prs-and-security/01-local-code-review/README.md)) and merge.
4. If the two branches touch nearby code, merge one, then rebase the other on `main` and re-run its tests before merging.
5. Exit the session and choose **remove**, or run `git worktree remove`.

### Subagents in worktrees

Give a subagent its own worktree with `isolation: worktree` in its frontmatter ([7.2](../02-custom-subagents/README.md)), or ask Claude to *"use worktrees for your agents"*:

```markdown
---
name: refactorer
description: Applies mechanical refactors across many files
isolation: worktree
---

Apply the requested refactor across every affected file, then run the tests
and report the results.
```

If the subagent makes no changes, its worktree is removed right away. Otherwise it stays until a periodic sweep (after `cleanupPeriodDays`), which still keeps worktrees with unpushed work.

### Doing it with plain git

For a specific existing branch, or a folder outside the repo, use git directly:

```bash
git worktree add ../project-feature-a -b feature-a
cd ../project-feature-a
claude
```

```bash
git worktree list
git worktree remove ../project-feature-a
```

## Hands-on example

Ship two features in parallel on your practice project. This is the syllabus exercise for this step.

**1. One-time setup** in the main checkout:

```bash
echo ".claude/worktrees/" >> .gitignore
cp <playbook>/07-parallel-agents/03-worktrees/examples/worktreeinclude.example .worktreeinclude
# edit .worktreeinclude to list your real gitignored config files
git add .gitignore .worktreeinclude && git commit -m "Set up Claude Code worktrees"
git push
```

Push so the default `"fresh"` base includes these files.

**2. Terminal 1:**

```bash
claude --worktree csv-export
```

```text
Install dependencies with pnpm install. Then add CSV export to the reports page,
following SPEC.md. Write the failing test first.
```

**3. Terminal 2**, at the same time:

```bash
claude --worktree tz-fix
```

```text
Install dependencies. Then fix the bug where report dates show in UTC instead of
the user's timezone. Write a failing test first.
```

**4. Check isolation.** In a third terminal:

```bash
git worktree list
```

```text
/home/you/app                                 a1b2c3d [main]
/home/you/app/.claude/worktrees/csv-export    a1b2c3d [worktree-csv-export]
/home/you/app/.claude/worktrees/tz-fix        a1b2c3d [worktree-tz-fix]
```

`git status` in the main checkout should be clean: neither session touched it.

**5. Finish each one.** In each session, commit, push and open a PR (or run `/ship`). Review and merge the first. Then, in the second session:

```text
Rebase this branch on the latest main, run the full test suite, and show me the output.
```

Merge the second.

**6. Clean up.** Exit each session (`/exit`). Because they have commits, you're asked to keep or remove. After merging, choose **remove**. Check with `git worktree list`.

## Use cases

| Situation | How |
| --- | --- |
| Two or three independent features at once | `claude --worktree <name>` per feature, one terminal each |
| Review a teammate's PR without disturbing your work | `claude --worktree "#1234"` |
| Continue from unpushed local commits | `worktree.baseRef: "head"` |
| A refactor subagent that might collide with your edits | `isolation: worktree` in the agent file |
| A one-off experiment you may throw away | Unnamed `claude --worktree`; exit clean and it's removed |
| A specific existing branch | `git worktree add ../dir <branch>`, then `claude` there |

## Common mistakes

- **Forgetting dependencies.** → Tests fail with "module not found" in the new worktree. **Fix:** `pnpm install` first, in the worktree.
- **No `.worktreeinclude`.** → The app can't start: `.env` is missing. **Fix:** list gitignored config in `.worktreeinclude`.
- **Choosing "remove" with uncommitted work you wanted.** → It's deleted with the branch. **Fix:** commit and push before exiting, or choose **keep**.
- **Leaving a secret only in the worktree's `.env`.** → Gitignored files don't count as work, so they can be removed at exit. **Fix:** keep the source of truth in the main checkout.
- **Not adding `.claude/worktrees/` to `.gitignore`.** → Your main checkout shows the worktrees as untracked files. **Fix:** add it once.
- **Running both features against the same dev server port or database.** → They interfere, even though their files are isolated. **Fix:** give each worktree its own port and, if needed, its own local database (the docs don't cover this; it's ordinary dev-environment hygiene).

## Senior-engineer tips

- **Two or three, not ten.** You still review every branch. The limit on parallel worktrees is your review capacity, not your machine.
- **Pick truly independent work.** Two features that both change the `Report` type will conflict at merge time. Isolation postpones conflicts; it doesn't remove them.
- **Merge small and often.** The longer two worktrees live, the bigger the rebase. Merge one, rebase the other, keep moving.
- **Name worktrees after the branch's purpose.** `csv-export` beats `bright-running-fox` when you come back tomorrow with `--resume`.
- **Know when not to use one:** a quick fix you'll finish in five minutes doesn't need its own checkout and dependency install.

## Try it yourself

- [ ] Set up `.gitignore` and `.worktreeinclude` on your practice project. *(done when: a new worktree has your `.env` without you copying it)*
- [ ] Ship two features in parallel worktrees and merge both cleanly. *(done when: both PRs are merged and `git worktree list` shows only the main checkout)*
- [ ] Review one PR with `claude --worktree "#<number>"`. *(done when: you reviewed and ran it without touching your current branch)*
- [ ] Give one subagent `isolation: worktree` and run it. *(done when: its changes landed on a separate branch and your checkout stayed clean)*

## Check your understanding

1. What does `claude --worktree api-docs` create, and where?
2. Your new worktree has no `.env`. What two fixes are there?
3. You exit a worktree session with uncommitted changes and choose "remove". What happens?
4. Does an isolated session stop *every* way of writing to the main checkout?
5. When would you set `worktree.baseRef` to `"head"`?

<details>
<summary>Answers</summary>

1. A folder `.claude/worktrees/api-docs/` on a new branch `worktree-api-docs`, branched from the remote default branch, with Claude started in it.
2. Add `.env` to `.worktreeinclude` (it's gitignored, so it will be copied), or copy it in manually.
3. The worktree folder and its branch are deleted, along with the uncommitted work.
4. No. It blocks Claude's edit tools, shell commands run from the main checkout, and redirected git commands. A command like `cp` into the main checkout isn't blocked by isolation; permissions and the sandbox still apply.
5. When the new work must build on commits you haven't pushed yet, or on your current feature branch.

</details>

## Quick reference

| Command or setting | Purpose |
| --- | --- |
| `claude --worktree <name>` / `-w` | New isolated session in `.claude/worktrees/<name>/` |
| `claude --worktree "#1234"` | Worktree from a pull request |
| `claude --worktree <name> --resume <session-id>` | Return to a kept worktree session |
| `"worktree": { "baseRef": "fresh" \| "head" }` | Start from remote default branch, or local `HEAD` |
| `.worktreeinclude` | Gitignored files to copy into new worktrees |
| `.claude/worktrees/` in `.gitignore` | Keep the main checkout clean |
| `isolation: worktree` | Subagent in its own worktree |
| `git worktree list` / `remove <path>` / `unlock <path>` | Manage worktrees with git |
| `git worktree add ../dir -b <branch>` | Manual worktree outside the repo |

## Sources

**Official docs:**

- [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees.md): starting a worktree session, environment setup, `.worktreeinclude`, base branch, pull requests, isolation, cleanup, resuming, subagent worktrees, manual git worktrees
- [Run agents in parallel](https://code.claude.com/docs/en/agents.md): worktrees as a support tool

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Custom subagents](../02-custom-subagents/README.md) · [⬆ Phase 7](../README.md) · [Agent view ➡](../04-agent-view/README.md)
