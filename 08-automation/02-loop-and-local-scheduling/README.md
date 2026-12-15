# 8.2 /loop and local scheduling

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 2 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~12 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **`/loop`** re-runs a prompt inside your **open session**: `/loop 5m check the deploy` (fixed interval), `/loop check the deploy` (Claude picks each wait, between 1 minute and 1 hour), or bare `/loop` (a built-in maintenance prompt, or your own `loop.md`).
- Loops are **session-scoped**: they fire only while Claude Code is running and idle, never mid-response. Close the terminal and they stop. Recurring tasks **expire after 30 days**.
- You can also ask in plain words: *"remind me at 3pm to push the release branch"*, *"what scheduled tasks do I have?"*, *"cancel the deploy check job"*.
- **Desktop scheduled tasks** run on your machine through the Claude desktop app, with no terminal open, as long as the app is running and the computer is awake.
- Pick where a job runs by what it needs: your open session (`/loop`), your machine (Desktop), the cloud with your laptop closed ([8.3](../03-cloud-scheduled-tasks/README.md)), or your CI ([8.4](../04-github-actions/README.md)).

## What it is

In plain words: some tasks are "check again in a while". Is the deploy done? Did CI pass? Any new review comments? Instead of remembering to ask, you tell Claude to ask itself on a schedule.

The docs: *"Session-scoped scheduled tasks let Claude re-run a prompt automatically on an interval within a Claude Code session. Use them to poll a deployment, babysit a PR, check back on a long-running build, or remind yourself to do something later in the session."*

Terms:

- **Session-scoped:** lives inside one Claude Code session; it ends when the session ends (restored on `--resume`, with exceptions).
- **Cron expression:** five fields, `minute hour day-of-month month day-of-week`. `0 9 * * 1-5` means weekdays at 9am. Claude writes these for you.
- **Self-paced loop:** a `/loop` without an interval, where Claude chooses each wait.

## Why it matters

You push a branch, CI takes 12 minutes, and a reviewer usually comments within the hour. Without a loop, you either keep checking (and lose focus) or forget (and the PR sits red overnight).

With `/loop check whether CI passed and address any review comments`, Claude checks on its own, shortly while CI is running and less often when nothing is happening. It fixes a failing job or answers a comment in the same session where it has all the context. You come back to a green PR.

## How it works

### Three ways to use `/loop`

| You type | What happens |
| --- | --- |
| `/loop 5m check the deploy` | Fixed schedule: Claude converts the interval to cron and confirms the job ID |
| `/loop check the deploy` | Self-paced: after each run Claude picks a delay of 1 minute to 1 hour, and prints the delay and why |
| `/loop` (or `/loop 15m`) | The built-in maintenance prompt, or your `loop.md` |

**Intervals:** `s`, `m`, `h`, `d`, as a leading token (`30m`) or a trailing clause (`every 2 hours`). Seconds round up to a minute. Intervals that don't fit cron cleanly (`7m`, `90m`) are rounded, and Claude tells you what it picked.

**Running a skill on a loop:** `/loop 20m /review-pr 1234`. Only skills Claude may invoke on its own run this way. Built-in commands (`/clear`, `/model`), skills with `disable-model-invocation: true` (including `/verify`), and MCP prompts arrive as plain text instead.

### The maintenance prompt and `loop.md`

A bare `/loop` works through, in order: continue unfinished work; tend to the branch's PR (review comments, failed CI, merge conflicts); then cleanup passes such as bug hunts when nothing else is pending. *"Each run goes through your session's permission checks before it pushes or deletes anything."*

To replace it with your own default, write a `loop.md`:

| Path | Scope |
| --- | --- |
| `.claude/loop.md` | This project (wins if both exist) |
| `~/.claude/loop.md` | Every project without its own |

Edits apply on the next iteration. Keep it short: content past 25,000 bytes is cut.

### One-time reminders and managing tasks

Ask in plain language:

```text
remind me at 3pm to push the release branch
```

```text
in 45 minutes, check whether the integration tests passed
```

```text
what scheduled tasks do I have?
```

```text
cancel the deploy check job
```

Under the hood Claude uses three tools: `CronCreate`, `CronList` and `CronDelete`. Each task has an 8-character ID. A session can hold up to 50.

### Stopping a loop

| Loop type | How to stop |
| --- | --- |
| Self-paced (`/loop <prompt>`) | `Esc` on an empty prompt while it waits. Claude can also stop it itself when the task is done |
| Fixed interval (`/loop 5m ...`) | Ask Claude to cancel it. `Esc` and `Ctrl+C` **don't** stop it |
| Any | It expires 30 days after it starts |

### When tasks actually fire

- Tasks fire **between your turns**, never while Claude is responding. If Claude is busy, the task waits.
- Times are in **your local timezone**.
- **Jitter:** to avoid every session hitting the API at once, recurring tasks run a little late (an hourly task up to 30 minutes late), and one-shot tasks on `:00` or `:30` run up to 90 seconds early. For precise one-shots, pick an odd minute: `3 9 * * *`, not `0 9 * * *`.
- **No catch-up:** a task that came due while Claude was busy fires once when it's idle, not once per missed interval.

### Limits of session scheduling

- Close the terminal or exit the session and tasks stop. Backgrounding the session (`/bg`, [7.4](../../07-parallel-agents/04-agent-view/README.md)) keeps loops running in a background session.
- `--resume` restores tasks that haven't expired, but missed runs don't fire. Rerun self-paced `/loop` commands after resuming.
- Each iteration is another turn in the same conversation, so it adds to the context. Best practices: *"don't leave one going in a long conversation."*
- To turn scheduling off: `CLAUDE_CODE_DISABLE_CRON=1`.

### Desktop scheduled tasks

The Claude desktop app can start a new session on a schedule, on your machine, with no terminal open. In the app's **Code** tab: **Scheduled** → **New task**, write the instructions, pick a local folder, set the schedule, permission mode and model, then **Create**.

What to know:

- *"Tasks only run while the desktop app is running and your computer is awake. If your computer sleeps through a scheduled time, the run is skipped."*
- On wake, Desktop runs **one** catch-up for the most recently missed time in the last seven days.
- Each task has its own permission mode; allow rules from `~/.claude/settings.json` also apply.
- The desktop app on Linux is a beta ([1.2](../../01-install-interfaces-sessions/02-vs-code-and-desktop/README.md)).

### Where should a job run?

From the docs' comparison, plus GitHub Actions from the syllabus:

| | `/loop` | Desktop task | Cloud task ([8.3](../03-cloud-scheduled-tasks/README.md)) | GitHub Actions ([8.4](../04-github-actions/README.md)) |
| --- | --- | --- | --- | --- |
| Runs on | Your machine, in your open session | Your machine | Anthropic's cloud | Your CI runners |
| Needs your machine on | Yes | Yes | **No** | No |
| Needs an open session | **Yes** | No | No | No |
| Sees local files and uncommitted changes | Yes | Yes | No (fresh clone) | No (checkout) |
| Minimum interval | 1 minute | 1 hour in the forms | 1 hour | GitHub's `schedule` rules |
| Best for | Polling while you work | Jobs that need local files | Jobs with your laptop closed, or on GitHub events | Jobs tied to repo events, versioned with your workflows |

## Hands-on example

Babysit a real PR on your practice project.

**1. Open a PR** for any small change and stay in that session.

**2. Start a self-paced loop:**

```text
/loop check whether CI passed and address any review comments
```

Claude checks, then prints something like *"next check in 4 minutes: CI is still running"*. Leave a review comment on the PR from GitHub and watch the next iteration respond to it.

**3. Check and stop it:**

```text
what scheduled tasks do I have?
```

Then press `Esc` on an empty prompt while it's waiting. You'll see `Pending wakeup cancelled`.

**4. Try a fixed interval and cancel it properly:**

```text
/loop 10m run the test suite and tell me only if something fails
```

Note the job ID Claude confirms. Pressing `Esc` won't stop this one, so ask:

```text
cancel the test suite loop
```

**5. Write your own default.** Copy [examples/loop.md](examples/loop.md) to `.claude/loop.md` and adjust it. It tells Claude what to do on a bare `/loop`, including "never push to main, never force-push, never merge". Run `/loop` and watch it follow your file.

**6. Set a one-time reminder:**

```text
in 30 minutes, remind me to review the open PRs
```

## Use cases

| Situation | Tool |
| --- | --- |
| Watch CI and review comments on the PR you're working on | Self-paced `/loop` |
| Poll a deploy every few minutes while you keep working | `/loop 5m check the deploy` |
| "Remind me at 3pm" | One-time reminder, in plain words |
| A daily summary that needs your local, uncommitted work | Desktop scheduled task |
| A nightly job that must run with your laptop closed | Cloud scheduled task (8.3) |
| A job on every PR, versioned in the repo | GitHub Actions (8.4) |

## Common mistakes

- **Expecting a loop to survive closing the terminal.** → It stops. **Fix:** `/bg` it, or use a Desktop or cloud task.
- **Pressing `Esc` to stop a fixed-interval loop.** → It keeps firing. **Fix:** ask Claude to cancel it by name or ID.
- **A loop in a long, cluttered conversation.** → Every iteration adds turns and cost to an already large context. **Fix:** loop in a focused session.
- **Scheduling at exactly 9:00 for a precise one-shot.** → It can fire up to 90 seconds early. **Fix:** an odd minute, such as 9:03.
- **Looping a user-only skill.** → It arrives as plain text and doesn't run. **Fix:** loop a skill Claude may invoke, or write the steps in the prompt.
- **Letting the computer sleep under a Desktop task.** → That run is skipped. **Fix:** turn on **Keep computer awake** in the app, or use a cloud task.

## Senior-engineer tips

- **Prefer self-paced for "watch this".** Claude checks often while something is changing and rarely when it isn't, which saves turns compared with a fixed 2-minute poll.
- **Put limits in `loop.md`.** A loop that can push needs the same rules as any automation: never `main`, never force-push, never merge. Write them down; branch protection enforces them ([8.6](../06-unattended-run-safety/README.md)).
- **Ask for silence when nothing happens.** "Tell me only if something fails" keeps the conversation readable over many iterations.
- **Know when a loop is the wrong tool.** For "keep working until X is true", use `/goal` ([4.6](../../04-everyday-engineering-workflow/06-the-goal-command/README.md)). For "react when CI fails", event triggers (8.3, 8.4) beat polling.

## Try it yourself

- [ ] Babysit one real PR with a self-paced `/loop` until it's green. *(done when: Claude fixed or answered at least one thing on its own, and you stopped the loop)*
- [ ] Write a `.claude/loop.md` with your project's rules and run a bare `/loop`. *(done when: an iteration followed your file, not the built-in prompt)*
- [ ] Set two one-time reminders and cancel one. *(done when: `what scheduled tasks do I have?` shows only the other)*
- [ ] For three recurring jobs you'd like (for example: CI watch, daily summary, weekly dependency PR), choose where each should run using the comparison table. *(done when: each has a location and a one-line reason)*

## Check your understanding

1. What's the difference between `/loop 5m check CI` and `/loop check CI`?
2. How do you stop a fixed-interval loop?
3. Your laptop was closed overnight. Did your `/loop` tasks run?
4. A Desktop scheduled task's computer slept through 9am. What happens?
5. Why might a task scheduled for 10:00 run at 10:20?

<details>
<summary>Answers</summary>

1. The first runs every 5 minutes on a fixed cron schedule. The second is self-paced: Claude picks each wait (1 minute to 1 hour) based on what it saw.
2. Ask Claude to cancel it (it uses `CronDelete` with the task ID). `Esc` and `Ctrl+C` don't stop fixed-interval loops.
3. No. Session tasks fire only while Claude Code is running and idle.
4. That run is skipped. When the computer wakes, Desktop starts one catch-up run for the most recently missed time (within the last seven days).
5. Jitter: recurring tasks start late by up to half the gap to the next run, capped at 30 minutes, to spread out API calls.

</details>

## Quick reference

| Command or file | Purpose |
| --- | --- |
| `/loop <interval> <prompt>` | Fixed-interval loop (`s`, `m`, `h`, `d`) |
| `/loop <prompt>` | Self-paced loop |
| `/loop` | Maintenance prompt or `loop.md` |
| `/loop 20m /skill-name args` | Loop a skill Claude may invoke |
| `.claude/loop.md`, `~/.claude/loop.md` | Your default for bare `/loop` |
| "remind me at 3pm to ..." | One-time reminder |
| "what scheduled tasks do I have?" / "cancel the ... job" | List / cancel (`CronList`, `CronDelete`) |
| `Esc` on an empty prompt | Stop a self-paced loop |
| `CLAUDE_CODE_DISABLE_CRON=1` | Turn session scheduling off |
| Desktop app → Code → Scheduled → New task | Local scheduled task |

## Sources

**Official docs:**

- [Run prompts on a schedule](https://code.claude.com/docs/en/scheduled-tasks.md): comparison of scheduling options, `/loop` forms, maintenance prompt, `loop.md`, stopping, reminders, managing tasks, firing and jitter, expiry, limitations
- [Desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md): creating, running requirements, missed runs, permissions
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Start runs on a schedule or an event"

**Video companion (Udemy):** 109

---

[⬅ Headless mode](../01-headless-mode/README.md) · [⬆ Phase 8](../README.md) · [Cloud scheduled tasks (routines) ➡](../03-cloud-scheduled-tasks/README.md)
