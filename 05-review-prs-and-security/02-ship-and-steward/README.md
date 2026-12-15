# 5.2 /ship and /steward

> **Phase 5 · Code review, pull requests and security** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- `/ship` takes a finished change all the way to a ready PR:
  1. it **commits, pushes and opens the PR** as you (on github.com);
  2. it **reviews** it with `/code-review` (default effort `high`);
  3. it **watches** the PR, fixing failing checks, merging the base branch in to resolve conflicts, and answering review comments;
  4. **you merge.**
- `/steward` skips the commit, PR and review, and **just starts the watch** on an existing PR.
- A watch runs **in your session** (keep it open), for up to **seven days** or until the PR is merged or closed. Stop it with `/ship stop`; check it with `/tasks`.
- When Claude acts without a message from you, Claude Code **blocks** merging, approving, turning on auto-merge and force-pushing. But a watch uses your `gh` and `git` sign-ins, so your **branch protection** is the real safety net.
- Run **`git status` first**: `/ship` can commit all uncommitted changes, including new files. It only checks for secrets by file name.

## What it is

**In plain English:** you've finished a feature. Instead of committing, pushing, opening the PR, waiting for CI, fixing a lint failure, replying to a reviewer and re-requesting review over two days, you type `/ship`. Claude does the mechanical parts and keeps the PR healthy while you work on something else. The one thing it leaves to you is the decision that matters: merging.

From the official docs, `/ship` runs four steps:

| Step | What happens |
| --- | --- |
| 1. **Pull request** | *"`/ship` can commit your work, push your branch, and open the pull request as you."* |
| 2. **Review** | Claude reviews with `/code-review` ([5.1](../01-local-code-review/README.md)) |
| 3. **Watch** | Claude keeps checking the PR from your session and pushes fixes |
| 4. **Merge** | *"Once the pull request is ready, merge it yourself."* |

`/steward` *"skips steps 1 and 2 and starts the watch."* Use it on your own open PR, or to restart a watch.

## Why it matters

The last mile of a PR is full of small interruptions: a flaky check, a lint rule CI enforces but your editor doesn't, a merge conflict after someone else's PR lands, a reviewer's "nit: rename this". Each one is minutes of work and a context switch. Across a team, they add days to delivery.

A watch handles these as they arrive, and the human merge stays the final judgment. But because a watch pushes code and runs things **with your credentials**, you need to know exactly what it can and can't do. That's most of this step.

## How it works

### Prerequisites

| Requirement | Detail |
| --- | --- |
| Claude Code | v2.1.330 or later |
| GitHub CLI | `gh` 2.63+, signed in with `gh auth login` |
| git | 2.38+ |
| Permission mode | **Auto mode** lets Claude work unattended. In Manual and acceptEdits, Claude waits at each prompt. In `bypassPermissions`, no watch starts. |
| Session | Keep it open, the computer awake and the branch checked out. *"In a background session, no watch starts."* |

### Running `/ship`

```text
/ship
```

With arguments (effort first):

```text
/ship low 41 +my-lint-bot
```

| Argument | Meaning |
| --- | --- |
| `low`, `medium`, `high`, `xhigh`, `max` | Review effort; **default `high`** (`/ship` only) |
| `41` or a PR URL | Which PR |
| `+botname` | On GitHub, also read that bot's comments |
| `stop` | End the watch |
| `terms` | Show what Claude may do during a watch and what limits it |

**What `/ship` commits and pushes:**
- On a github.com repo (not a fork), it commits uncommitted changes, pushes and opens the PR before the review.
- On the default branch, it commits to a **new branch** and switches your checkout to it.
- Before the commit and before the push, a line ending `Esc to cancel` appears. Press `Esc` within a few seconds to cancel. If a commit was already made, undo it with `git reset HEAD~1`.
- It **stops and leaves it to you** when someone else's PR is on the branch, when a file whose name suggests a secret (like `.env`) is uncommitted in a non-public repo, or in a public repo (uncommitted changes aren't committed).
- For a draft PR, another base branch, a PR template or a fork, open the PR yourself, then run `/ship`.

### What a watch does

On GitHub, in auto mode, the docs list:

- *"Works on the review findings that it judges to be problems"*
- *"Can post one comment that sums up its review"*
- *"Pushes commits to your branch"*
- *"Merges the base branch into yours, to resolve conflicts or bring your branch up to date"*
- *"Works on failing checks, and re-runs failed ones"*
- *"Answers review comments, resolves threads, and re-requests reviews"*

It reads comments from you and people with write access (and Claude's bot on github.com; other bots need `+botname`). When checks pass and comments are answered, Claude says so in the session.

**Other hosts** (GitLab, Bitbucket, Azure DevOps): a watch works without `gh`, but `/ship` doesn't open the PR. Push and open it yourself, then run `/ship` or `/steward`. Claude only reads checks and comments there.

### Checking, stopping and restarting

| Want to | Do |
| --- | --- |
| Check it's running | `/tasks`: it's listed as a scheduled task whose name starts with `/steward --tend` |
| Stop it | `/ship stop` (ends after the current turn); press `Esc` to stop the turn too |
| Restart it | `/steward` |
| Ask Claude to check with you first | e.g. *"From now on, don't push code changes or reply to reviewers without asking me first. Show me the review findings and wait."* |
| Give watches repo-specific instructions | `.claude/skills/steward/SKILL.md` |

**A watch ends when** the PR is merged or closed, seven days pass, you press `Esc` or `Ctrl+C`, or you run `/clear`, `/resume` or `/branch`, among other causes.

### What Claude Code blocks, and the exceptions

> "When Claude acts without a message from you, Claude Code blocks `gh` and `git` commands that merge the pull request, approve it, turn on auto-merge, or force-push."

The exceptions matter:

| Exception | What it means |
| --- | --- |
| **Auto-merge was already on** | The host merges when checks pass. Turn it off with `gh pr merge --disable-auto <number>` |
| **You send a message while Claude is idle** | The limits are off during that answer. *"In auto mode, Claude may then be allowed to merge."* |
| **Your sign-ins** | *"The watch uses your `gh` and `git` sign-ins, so it could still merge a pull request that your repository's branch rules let you merge without another person's approval."* |

The real protection is a **branch rule on `main`** that requires a human approval and passing checks. Set it up before you use watches.

**Trust:** a watch runs code from your branch on your computer. *"Run a watch only where you trust everyone who can merge to the base branch or push to your branch."*

### Safety before you `/ship`

From the docs:

- *"`/ship` can commit all your uncommitted changes, new files included."* Run `git status`, delete unwanted files, or set them aside with `git stash push -u -- <file>`.
- *"`/ship` looks for secrets by file name, such as `.env`, so look inside your files yourself. A deny rule such as `Read(./notes.txt)` doesn't keep a file out of the commit."*
- The commit message is written from your conversation, and *"anyone who can see the pull request can read that message."*
- Unpushed commits on the branch can go up with Claude's next push.

**Cost:** *"Both commands run in your session, so their work counts against your usage."* A usage limit can end a watch early ([3.4](../../03-context-models-and-cost/04-managing-costs/README.md)).

**Turning it off** for an organization: `{"skillOverrides": {"ship-local": "off", "steward": "off"}}` in settings, or `CLAUDE_CODE_DISABLE_SHIP=1`.

## Hands-on example

Use your practice repo on GitHub, with `gh` signed in.

**0. Protect `main` first.** On GitHub, add a branch rule for `main` that requires a pull request review and passing status checks. Without it, a watch could merge a PR your rules allow you to merge alone.

**1. Prepare a finished change.** Use a feature branch from Phase 4 (or make a small change on a new branch), then:

```bash
git status
```

Remove or stash anything you don't want committed. Check new files' contents for secrets.

**2. Ship it.** Switch to auto mode (`Shift+Tab`), then:

```text
/ship
```

**What you should see:** `Esc to cancel` lines before the commit and push, a new PR, a review with findings, then the watch starting.

**3. Check the watch.**

```text
/tasks
```

Find the task named `/steward --tend…`. Leave a review comment on the PR from GitHub (e.g. *"please rename `fmt` to `formatDate`"*) and watch Claude respond and push a fix.

**4. Merge it yourself** (the syllabus exercise). When checks pass and comments are answered, review the final diff on GitHub and merge.

**5. Practise `/steward`.** On another open PR of yours:

```text
/steward
```

Then stop it:

```text
/ship stop
```

## Use cases

| Situation | Command |
| --- | --- |
| Finished change, nothing pushed yet | `/ship` |
| PR already open; want CI and comments handled | `/steward` |
| Quick, low-risk change | `/ship low` |
| Your repo has a lint bot whose comments matter | `/ship +my-lint-bot` |
| GitLab or Bitbucket repo | Push and open the MR yourself, then `/steward` |
| Need to see the limits first | `/ship terms` |

## Common mistakes

- **Running `/ship` with a messy working tree** → scratch files and debug changes get committed. **Fix:** `git status` first; stash or delete.
- **Relying on file-name secret detection** → a secret inside `config.ts` isn't caught. **Fix:** look inside new files yourself.
- **No branch protection** → a watch could merge with your credentials. **Fix:** require reviews and checks on `main` before using watches.
- **Closing the session and expecting the watch to continue** → it runs in your session. **Fix:** keep it open (or use cloud alternatives such as `/autofix-pr`, covered in the docs).
- **Starting a watch in Manual mode and walking away** → it waits at the first prompt. **Fix:** auto mode, with deny rules for anything you never want.

## Senior-engineer tips

- **You merge. Always.** The value of the loop is that a human makes the final call. Treat any path to an automatic merge as a configuration bug.
- **Branch rules are part of your Claude Code setup.** Required reviews and checks on `main` protect you from every automation, not just this one.
- **Review the watch's commits.** Each fix it pushes is code too. Skim them before you merge.
- **Give watches team instructions.** `.claude/skills/steward/SKILL.md` can say how your team handles flaky checks, which bots to trust, and when to ask.
- **Mind the cost of long watches.** A week-long watch on a busy PR spends usage. Stop watches on PRs you've abandoned.

## Try it yourself

- [ ] Add a branch rule to `main` requiring a review and passing checks. *(done when: you can't merge an unreviewed PR)*
- [ ] Ship one feature end to end with `/ship` and merge it yourself (the syllabus exercise). *(done when: merged by you, after the watch reported it ready)*
- [ ] Leave one review comment during a watch and see Claude handle it. *(done when: the thread is answered and resolved)*
- [ ] Run `/ship terms` and read what a watch may do. *(done when: you can list what's blocked and the exceptions)*

## Check your understanding

1. What are `/ship`'s four steps, and which one does Claude never do on its own?
2. How is `/steward` different from `/ship`?
3. Where does a watch run, and what ends it?
4. Name the actions Claude Code blocks during a watch, and two exceptions.
5. Why run `git status` before `/ship`?

<details>
<summary>Answers</summary>

1. Pull request (commit, push, open), review, watch, merge. You merge; Claude doesn't merge on its own.
2. `/steward` skips the commit, PR and review, and starts the watch on an existing PR.
3. In your Claude Code session (not in a background session). It ends when the PR is merged or closed, after seven days, on `/ship stop`, `Esc`, `Ctrl+C`, `/clear`, `/resume`, `/branch`, and other causes.
4. When Claude acts without a message from you: merging, approving, turning on auto-merge, force-pushing. Exceptions: auto-merge already on; you sending a message while Claude is idle (in auto mode it may then merge); and your sign-ins can merge anything your branch rules allow.
5. `/ship` can commit all uncommitted changes, new files included, and only detects secrets by file name.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/ship [level] [pr] [+bot]` | Commit, push, open PR, review (default `high`), watch |
| `/steward [pr] [+bot]` | Start a watch on an existing PR |
| `/ship stop` | End the watch |
| `/ship terms` | Show what a watch may do |
| `/tasks` | Find the watch (`/steward --tend…`) |
| `git reset HEAD~1` | Undo a `/ship` commit you cancelled before the push |
| `gh pr merge --disable-auto <n>` | Turn off auto-merge on a PR |
| `.claude/skills/steward/SKILL.md` | Repo instructions for watches |
| `CLAUDE_CODE_DISABLE_SHIP=1` | Turn off `/ship` and `/steward` |

## Sources

**Official docs:**

- [Get a pull request ready with /ship and /steward](https://code.claude.com/docs/en/ship-command.md): when to use them, prerequisites, what `/ship` commits and pushes, what a watch does, checking and stopping, what Claude Code blocks, when a watch can lead to a merge, arguments, turning them off
- [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local.md): the review step

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Local review with /code-review](../01-local-code-review/README.md) · [⬆ Phase 5](../README.md) · [Ultrareview ➡](../03-ultrareview/README.md)
