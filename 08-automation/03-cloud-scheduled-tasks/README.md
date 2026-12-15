# 8.3 Cloud scheduled tasks (routines)

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 3 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~14 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- A **cloud scheduled task** (formerly called a **routine**) is a saved Claude Code setup: a **prompt**, one or more **repositories** and a set of **connectors**. It runs on Anthropic's cloud, so it **keeps working with your laptop closed**. It's a **research preview** at the time of writing.
- **Triggers:** a **schedule** (hourly, nightly, weekly, or once at a set time), an **API** call (HTTP POST with a bearer token), or a **GitHub** event (pull request, release, issue). One task can have several.
- Create one at **claude.ai/code/routines**, in the desktop app, or with **`/schedule`** in the CLI (needs a claude.ai sign-in, not an API key). Available on Pro, Max, Ultra, Team and Enterprise.
- Each run is a **fresh clone** and a full cloud session, usually in **auto mode**. Claude pushes to **`claude/`-prefixed branches** unless the prompt says otherwise. Runs act **as you** on GitHub and connectors, and count against **your plan's usage**.
- Protect `main` with a **branch rule the task can't bypass**, write a **self-contained prompt**, and **read the first few runs' transcripts**: a run marked **Succeeded** only means the session ended normally.

## What it is

In plain words: `/loop` ([8.2](../02-loop-and-local-scheduling/README.md)) needs your open session. A cloud scheduled task is a job description you save once. Anthropic's cloud starts a new Claude Code session for it whenever a trigger fires, clones your repository, does the work and saves the session for you to read.

The docs: *"A cloud scheduled task, formerly a routine, is a saved Claude Code configuration: a prompt, one or more repositories, and a set of connectors, packaged once and run automatically. Scheduled tasks execute on Anthropic-managed cloud infrastructure... so they keep working when your laptop is closed."*

Terms:

- **Trigger:** what starts a run: a schedule, an API call or a GitHub event.
- **Connector:** an MCP connection configured on your claude.ai account, such as Slack or Linear ([6.4](../../06-extending-claude-code/04-mcp/README.md)).
- **Cloud environment:** what the run's machine can reach (network access), its environment variables and a setup script.

The old name, **routines**, still appears: in the URL `claude.ai/code/routines`, the CLI alias `/routines`, and the API.

## Why it matters

A team agreed to update dependencies "every Monday". It happened twice. Then people were busy, updates piled up, and a security patch sat unapplied for six weeks.

A weekly cloud task does it every Monday whether anyone remembers or not: update the safe packages, run the tests and typecheck, and open a PR with the results. A human still reviews and merges. The automation handles *remembering and preparing*; people handle *deciding*.

The other strength is reacting to events: a task can start the moment a PR opens or an alert fires, with no machine of yours involved.

## How it works

```mermaid
flowchart LR
    S[Schedule<br/>weekly, 9:07] --> R[Cloud scheduled task<br/>prompt + repos + connectors]
    A[API call<br/>POST /fire] --> R
    G[GitHub event<br/>pull_request.opened] --> R
    R --> C[New cloud session:<br/>fresh clone, auto mode]
    C --> B[Push to claude/... branch<br/>open a PR]
    B --> H[You review in History,<br/>then merge]
```

### Creating a task

**From the web** (claude.ai/code/routines → **New task**):

1. **Name and prompt.** *"The task runs autonomously, so the prompt must be self-contained and explicit about what to do and what success looks like."*
2. **Trigger:** Schedule, GitHub event or API (click **+** to add more than one).
3. **Repository:** one or more GitHub repos. Each is cloned at the start of every run.
4. **Cloud environment:** network access, environment variables, setup script. **Default** has **Limited** network access with **Allow package managers** on.
5. **Model and effort.**
6. **Connectors** (under **Advanced settings**): all your connectors are included by default. *"Remove any the task doesn't need: Claude can use an included connector during a run, including writes."*
7. **Create.** Use **Run now** to test immediately.

**From the CLI:**

```text
/schedule daily PR review at 9am
```

```text
/schedule in 2 weeks, open a cleanup PR that removes the feature flag
```

Claude asks follow-up questions about the schedule, repos and prompt, then saves the task to your account. `/schedule` needs a **claude.ai subscription sign-in**. If `ANTHROPIC_API_KEY` is set in your shell, it takes precedence and `/schedule` won't work; unset it.

### Triggers

**Schedule.** Presets (hourly, daily, weekly) or a one-off time. Things to know:

- Runs set exactly on the hour can start several minutes late. Pick a few minutes past, such as 9:07.
- Custom cron (`0 */2 * * *`) is set in the edit dialog or with `/schedule update`. Anything more often than hourly is rejected.
- A plain five-field cron expression is in **UTC**; presets use your local time.

**API.** In the edit dialog, add an **API** trigger, copy the **Fire URL** and generate a token (shown **once**). Then:

```bash
curl -X POST https://api.anthropic.com/v1/claude_code/routines/<task-id>/fire \
  -H "Authorization: Bearer <your-token>" \
  -H "anthropic-beta: experimental-cc-routine-2026-04-01" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sentry alert SEN-4521 fired in prod. Stack trace attached."}'
```

The optional `text` arrives wrapped in a `<routine-fire-payload>` block marked as **untrusted data**. Claude won't follow instructions in it unless your saved prompt says to use it, for example *"Investigate the alert described in the routine-fire-payload block."* The `/fire` endpoint is behind a dated beta header and may change.

**GitHub event.** Pull request, release or issue events, optionally narrowed to one action (`pull_request.opened`) and filtered (author, title, base branch, labels, draft, merged...). The **Claude GitHub App** must be installed on the repository ([8.4](../04-github-actions/README.md)). Each event starts its own session.

### What a run can do, and as whom

- *"Scheduled tasks belong to your individual claude.ai account... Anything a scheduled task does through your connected GitHub identity or connectors appears as you."*
- **Permissions:** a run starts in **auto mode** ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md)), where a classifier allows or blocks actions. It stops and waits for you only for things like ask rules or repeated blocks. Open the run to answer.
- **Network:** limited to the environment's allowlist (package registries, cloud provider APIs, common dev domains). A blocked host fails with an error such as `403` or `ENOTFOUND`. Add domains in the environment settings.
- **Secrets:** environment variables are visible to anyone who uses that environment; store API keys as network secrets instead.

### Branches and `main`

From the docs: *"Claude pushes its work to a branch prefixed with `claude/` unless your prompt directs it to push to another branch. To control which branches a run can push to, use branch protection rules or rulesets on GitHub."*

The important detail: GitHub applies those rules *to the GitHub access you connected*, *"so a rule that access can bypass doesn't block a run's push."* If you're a repo admin who can bypass branch protection, so can your task. Best practices puts it as a warning: *"Before you leave a cloud scheduled task running, protect `main` with a GitHub branch rule the task can't bypass."*

### Watching runs

The task's detail page lists every run under **History**. Click a run to open it as a full session: what Claude did, the changes, and a button to create a PR.

The status says **how the session ended, not whether the work was done**:

| Status | Means |
| --- | --- |
| **Succeeded** | The session ended without a reported failure. Blocked requests or unfinished work show only in the transcript |
| **Failed** | The session didn't finish normally |
| **Cancelled** | The run's session was archived |

So *"open the run and read its transcript to see what happened."*

### Usage and limits

- Runs *"draw down subscription usage the same way interactive sessions do."* See claude.ai/settings/usage.
- Hourly limits, separate from usage: 100 scheduled runs per hour per account; **Run now**, API fires and re-running a one-off share 30 per hour per task. No overage on these.
- If your GitHub connection expires, the task skips runs for up to 72 hours, then turns off until you reconnect.
- Team and Enterprise Owners can turn scheduled tasks off for the whole organization.

## Hands-on example

The syllabus exercise: a weekly dependency-update PR, watched for its first three runs.

**1. Protect `main`.** On GitHub, add a branch rule (or ruleset) for `main` requiring a PR with one approval and passing checks, and **don't allow bypassing**, including for admins ([5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)). This is what actually stops a run from pushing to `main`.

**2. Write the prompt.** Start from [examples/weekly-deps-prompt.md](examples/weekly-deps-prompt.md). It's self-contained: what to do, which checks to run, what "done" means (an open PR or a one-line "no safe updates" message), and the rules (never `main`, never force-push, never merge).

**3. Create the task** at claude.ai/code/routines:

| Field | Value |
| --- | --- |
| Name | Weekly dependency updates |
| Prompt | Your edited prompt |
| Trigger | Schedule, weekly, Monday 9:07 |
| Repository | Your practice repo |
| Environment | Default (package managers allowed) |
| Connectors | Remove all; this task needs none |

Or from the CLI:

```text
/schedule every Monday at 9:07, run the weekly dependency update for this repo
```

and paste the prompt when Claude asks for it.

**4. Test it now.** Click **Run now**. Open the run from **History** and read the transcript. Did `pnpm install` work in the cloud environment? Did it run the tests? Did it push to a `claude/` branch?

**5. Watch the first three runs.** For each: open the transcript, check the PR (if any), and note anything surprising in your `NOTES.md`. Fix the prompt after each surprise. Merge a PR only after your own review.

**6. Decide.** After three good runs, leave it on. If not, pause it with the on/off switch until the prompt is fixed.

## Use cases

From the docs' examples, adapted:

| Task | Trigger | Output |
| --- | --- | --- |
| Weekly dependency updates | Schedule | A PR with test results |
| Nightly backlog triage | Schedule + issue tracker connector | Labeled issues and a summary |
| Review every new PR against your checklist | GitHub `pull_request.opened` | Review comments |
| Investigate a production alert | API, called by your monitoring tool | A draft PR with a fix, or a diagnosis |
| Verify a deploy | API, called by your CD pipeline | A pass/fail summary |
| Keep docs in sync with code | Weekly schedule | Update PRs on the docs repo |

## Common mistakes

- **A prompt that depends on context you didn't write down.** → The run guesses. **Fix:** say what to do, which checks to run and what "done" looks like.
- **Trusting "Succeeded".** → It only means the session ended normally. **Fix:** read the transcript of every early run.
- **Branch protection your own account can bypass.** → The task can push to `main` as you. **Fix:** rules with no bypass, including for admins.
- **Leaving every connector attached.** → A task that only updates dependencies can also post to Slack or write to Linear. **Fix:** remove connectors the task doesn't need.
- **`/schedule` with `ANTHROPIC_API_KEY` set.** → "Unknown command" or an Enterprise message. **Fix:** unset the key; `/schedule` needs a claude.ai sign-in.
- **Scheduling 9:00 sharp for timing-sensitive work.** → It may start several minutes late. **Fix:** pick 9:07.
- **Acting on API `text` without opting in.** → Claude treats the payload as untrusted and may ignore it. **Fix:** reference the `routine-fire-payload` block explicitly in the prompt, and keep the token secret.

## Senior-engineer tips

- **Let the task prepare, never decide.** The task opens PRs; people merge. Write "never merge" into the prompt *and* enforce it with branch rules.
- **Least privilege, three times:** only the repos it needs, only the connectors it needs, and the narrowest network access that works.
- **Pin a done condition.** "An open PR with passing checks, or the line 'No safe updates this week'" is easy to verify in History. "Keep dependencies fresh" isn't.
- **Remember it's you.** Commits, PRs and connector actions carry your name. Would you be comfortable explaining each one?
- **Research preview means "check again".** Triggers, limits and the API may change; re-read the docs page before relying on a detail.

## Try it yourself

- [ ] Protect `main` on your practice repo with a rule that can't be bypassed. *(done when: a direct push to `main` from your own account is rejected)*
- [ ] Create the weekly dependency task and click **Run now**. *(done when: you've read the transcript and it pushed to a `claude/` branch or reported "no safe updates")*
- [ ] Watch its first three scheduled runs and refine the prompt each time. *(done when: three runs are reviewed and your notes list what you changed)*
- [ ] Optional: add a GitHub `pull_request.opened` trigger to a second task that reviews new PRs. *(done when: opening a PR starts a run you can see in History)*

## Check your understanding

1. What does a cloud scheduled task have that `/loop` doesn't?
2. Name the three trigger types.
3. A run shows **Succeeded**. Does that mean the work is done?
4. Why might your branch rule fail to stop a task from pushing to `main`?
5. Why might `/schedule` say it's unavailable in your terminal?

<details>
<summary>Answers</summary>

1. It runs in the cloud without your machine or an open session, can be triggered by API calls and GitHub events, and starts each run from a fresh clone.
2. Schedule, API and GitHub event.
3. No. It means the session ended without a reported failure. Read the transcript to see what actually happened.
4. GitHub applies the rule to the GitHub access you connected. If your account can bypass the rule, so can the task.
5. It needs a claude.ai subscription sign-in. An API key (`ANTHROPIC_API_KEY`), an `apiKeyHelper`, being signed out, or an organization policy can block it.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| claude.ai/code/routines | Create, edit, watch tasks (web) |
| `/schedule <description>` (alias `/routines`) | Create from the CLI |
| `/schedule update` | Change a task, such as a custom cron |
| Schedule / API / GitHub event | Trigger types |
| `POST .../routines/<id>/fire` + bearer token | API trigger |
| `<routine-fire-payload>` | Untrusted API `text`, used only if your prompt says so |
| `claude/` branches | Where runs push by default |
| **Run now**, **History**, on/off switch | Test, review runs, pause |
| claude.ai/settings/usage | Usage the runs consume |

## Sources

**Official docs:**

- [Automate work with scheduled tasks](https://code.claude.com/docs/en/routines.md): what a task is, research-preview status, plans, creating from the web and CLI, triggers (schedule, API, GitHub), repositories and branch permissions, permission prompts during a run, environments and network, watching runs, usage and limits, troubleshooting
- [Run prompts on a schedule](https://code.claude.com/docs/en/scheduled-tasks.md): comparison with Desktop tasks and `/loop`
- [Best practices](https://code.claude.com/docs/en/best-practices.md): protecting `main` and watching the first runs

**Video companion (Udemy):** 111

---

[⬅ /loop and local scheduling](../02-loop-and-local-scheduling/README.md) · [⬆ Phase 8](../README.md) · [GitHub Actions ➡](../04-github-actions/README.md)
