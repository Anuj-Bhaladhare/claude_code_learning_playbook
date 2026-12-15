# 10.1 Making your plan last

> **Phase 10 · Habits and reference** · Step 1 of 3
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~11 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Subscription plans have usage **windows**: when you run out you'll see *"You've hit your session limit"* or *"You've hit your weekly limit"*. These are shared across all models, so switching with `/model` doesn't help. Exact allowances are on claude.com/pricing and change over time.
- **Check `/usage` daily.** On Pro and above it shows plan usage bars and a breakdown of what used your limit (skills, subagents, plugins, MCP servers) with **recommendations** for anything behind 10% or more of recent usage, such as long context or cache misses. Press `d` / `w` for the last day or week.
- **Match model and effort to the task**, pick them at the start (switching models mid-session breaks the prompt cache), and **`/clear` between unrelated tasks**: the docs say *"Stale context wastes tokens on every subsequent message."*
- **Limit background work.** `/loop`, scheduled tasks, `/goal` check-ins, subagents, workflows, agent teams and PR watches all spend while you aren't typing.
- **When you hit the limit:** save notes for the next session, wait for the reset (Claude Code can continue automatically on recent versions), or use **usage credits** (`/usage-credits`) if you've chosen to.

## What it is

In plain words: your plan gives you a budget of usage in rolling windows. Every request re-sends the conversation, so *how* you work decides how far the budget goes. This step collects the habits from Phase 3 and the costs of later phases into one routine.

You learned the mechanics in Phase 3: the context window ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)), prompt caching ([3.2](../../03-context-models-and-cost/02-prompt-caching/README.md)), models and effort ([3.3](../../03-context-models-and-cost/03-models-and-effort/README.md)) and `/usage` ([3.4](../../03-context-models-and-cost/04-managing-costs/README.md)). Phases 6–8 added features that spend in the background. Now you put it together.

## Why it matters

A developer on Pro hit the weekly limit on Wednesday, three weeks in a row. `/usage` showed why: one long session they kept open for days (every turn re-sent a huge context), a `/loop` checking CI every 5 minutes overnight, and an MCP server with dozens of tools they never used.

After three changes (`/clear` between tasks, self-paced loops stopped at the end of the day, the unused server turned off), the same work fit in the week. Nothing about the work changed, only the habits.

## How it works

### Read `/usage`

```text
/usage
```

What you'll find, from the costs docs:

| Part | What it tells you |
| --- | --- |
| Plan usage bars | How much of the current windows you've used |
| **Attribution** | Recent usage by skill, subagent, plugin and MCP server, as percentages |
| **Recommendations** | One row per suggested change, starting with the share of usage it applies to, e.g. `25%  Trim ~/code/api/CLAUDE.md · 49k tokens per request` |
| **Loops** | The heaviest `/loop` and session-scheduled tasks |
| Prompt cache line | Cache hit rate, misses and their likely cause, warm or cold |

A recommendation's percentage says *how much usage the row applies to*, not how much the change saves. Press `d` or `w` to switch between 24 hours and 7 days.

The **Session** block's dollar cost is for API users. On a subscription, usage is included in your plan, so watch the bars and breakdown instead.

### The docs' ways to reduce usage

The costs page lists these, in order:

| Habit | In practice | Step |
| --- | --- | --- |
| Manage context proactively | `/clear` between tasks (`/rename` first to find it later); `/compact <focus>` | 3.1 |
| Choose the right model | *"Start with Opus for most coding... switch to Sonnet... for lighter, well-scoped tasks"*; `model: haiku` for simple subagents | 3.3 |
| Reduce MCP overhead | Prefer CLIs (`gh`, `aws`); turn off unused servers in `/mcp` | 6.4 |
| Code intelligence plugins | Symbol lookup instead of reading many files | 6.5 |
| Offload to hooks and skills | Hooks can filter long output; skills load only when needed | 6.2, 6.3 |
| Move instructions from `CLAUDE.md` to skills | Keep `CLAUDE.md` under 200 lines | 2.1 |
| Adjust thinking | Lower `/effort` for simple tasks | 3.3 |
| Delegate verbose work to subagents | Tests and logs in a subagent; only a summary returns | 7.2 |
| Manage agent team costs | Teams use about 7x the tokens when teammates run in plan mode; use Sonnet for teammates | 7.5 |
| Write specific prompts | *"add input validation to the login function in auth.ts"* needs few file reads | 4.7 |
| Work efficiently on complex tasks | Plan mode, early course correction, a check to run | 4.x |

### Match model and effort to the task

Decide at the **start** of a session; switching models mid-session means a slow, uncached turn ([3.2](../../03-context-models-and-cost/02-prompt-caching/README.md)).

| Task | Model | Effort |
| --- | --- | --- |
| Quick questions, renames, small fixes | Sonnet | low |
| Normal feature work | Your default (Opus on Pro and above at the time of writing) | default |
| Subtle bugs, schema changes, architecture | Opus | high or xhigh |
| Simple subagent jobs (tests, logs) | `model: haiku` in the agent file | — |

### Background work that spends while you're away

The costs page lists what can make usage climb in a long session: long context, cache misses, scheduled tasks, background command check-ins, cross-session messages, goal check-ins, subagents and workflows, agent teammates and compaction. From earlier phases:

| Feature | Keep it in check by |
| --- | --- |
| `/loop` ([8.2](../../08-automation/02-loop-and-local-scheduling/README.md)) | Self-paced rather than every few minutes; stop it at the end of the day |
| Cloud scheduled tasks ([8.3](../../08-automation/03-cloud-scheduled-tasks/README.md)) | Weekly rather than hourly; only what you'll review |
| `/goal` ([4.6](../../04-everyday-engineering-workflow/06-the-goal-command/README.md)) | A turn limit and a clear condition |
| `/ship` watches ([5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)) | `/ship stop` when you merge |
| Agent teams, workflows ([7.5](../../07-parallel-agents/05-agent-teams/README.md), [7.6](../../07-parallel-agents/06-workflows-and-batch/README.md)) | Small slices first; Sonnet for teammates |
| Idle sessions | Session recap and idle compaction can use tokens while idle; `/clear` or exit finished sessions |

### When you hit the limit

| Message | What it means | What to do |
| --- | --- | --- |
| *"You've hit your session limit"* / *"weekly limit"* | A plan usage window is used up, across all models | Wait for the reset time shown; `/model` won't help |
| *"You've hit your Opus limit"* (or Sonnet) | A model-specific limit | Switching to another model family with `/model` keeps you working |
| A context or auto-compact warning | Not a usage limit | `/compact` or `/clear` ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)) |

Your options:

1. **Save your place.** Ask Claude to write a short handover file (what's done, what's next, open questions) before the session ends, so the next session starts from it.
2. **Wait and continue.** On Claude Code v2.1.234 or later, Claude Code can wait and continue the interrupted task after the reset; `/rate-limit-options` lets you pick that when it doesn't start on its own.
3. **Usage credits.** `/usage-credits` (with a claude.ai sign-in) manages credits that let you keep working past the limit, at extra cost.
4. **A bigger plan,** if you regularly run out.

## Hands-on example

A one-week usage routine.

**1. Every morning,** open `/usage`:

- Note the plan bars.
- Read the **Recommendations**. Act on any row over 20%.
- Check **Loops**: anything still running from yesterday?

**2. Keep a log** for a week. Reuse the template from 3.4: [usage-log.md](../../03-context-models-and-cost/04-managing-costs/examples/usage-log.md). One row per task: model, effort, roughly how much of the window it used.

**3. Apply one change per day** from the recommendations, for example:

```text
/mcp
```

Turn off a server you didn't use this week. Or trim `CLAUDE.md` with `/doctor prompt-audit`.

**4. Before a limit hits,** practise the handover:

```text
Write HANDOVER.md: what we finished, what's next, open questions and the exact
commands to run first. Keep it under 30 lines.
```

**5. At the end of the week,** compare your first and last day in `/usage` (press `w`). Write down your two most expensive habits and what you changed.

## Use cases

| Situation | Habit |
| --- | --- |
| Switching from one feature to an unrelated bug | `/rename`, then `/clear` |
| A long research question | Delegate to an Explore subagent |
| A quick rename across a few files | Sonnet, low effort |
| A cache-miss recommendation in `/usage` | Avoid model switches mid-session; don't leave sessions idle for long |
| Usage climbs overnight | Check Loops in `/usage`; stop or slow scheduled work |
| You hit the weekly limit on day 5 | Handover file, wait for the reset, review the week's breakdown |

## Common mistakes

- **One session for everything.** → Every turn pays for all earlier tasks. **Fix:** one task, one session; `/clear` between tasks.
- **Switching models mid-session.** → A slow, uncached turn. **Fix:** choose at the start.
- **Max effort for everything.** → More tokens on simple tasks. **Fix:** match effort to difficulty.
- **Forgetting background work.** → Usage grows while you sleep. **Fix:** check Loops in `/usage` daily.
- **Trying `/model` at a session or weekly limit.** → These windows are shared across models. **Fix:** wait for the reset or use usage credits.
- **Ignoring `/usage` recommendations.** → The same expensive pattern every day. **Fix:** act on one recommendation per day.

## Senior-engineer tips

- **Spend on judgment, save on routine.** Opus and high effort for design and hard bugs; Sonnet, low effort and Haiku subagents for the mechanical parts.
- **The handover file is a superpower.** It saves usage at limits *and* makes any fresh session faster to start.
- **Measure before cutting.** The breakdown tells you which habit actually costs. Don't guess.
- **Background work needs an owner.** For every loop, watch or scheduled task, know who turns it off and when.

## Try it yourself

- [ ] Check `/usage` every day for one week and act on one recommendation each day. *(done when: the Phase 10 checklist item is ticked and you've noted each change)*
- [ ] Find your two most expensive habits from the week's breakdown. *(done when: you've written what you changed for each)*
- [ ] Practise a handover file at the end of a long session and start the next session from it. *(done when: the new session continued without you re-explaining anything)*

## Check your understanding

1. You hit "You've hit your session limit". Will switching to Sonnet help?
2. What does a `25%` at the start of a `/usage` recommendation row mean?
3. Why pick the model at the start of a session?
4. Name three features that use tokens while you aren't typing.
5. What are your options when you hit a limit?

<details>
<summary>Answers</summary>

1. No. Session and weekly windows are shared across all models. (A model-specific limit, such as an Opus limit, is different: switching families does help there.)
2. That the recommendation applies to 25% of your recent usage, not that it would save 25%.
3. Switching models mid-session breaks the prompt cache, so the next turn is slow and uncached.
4. Any three of: `/loop` and scheduled tasks, `/goal` check-ins, subagents and workflows, agent teammates, background command check-ins, cross-session messages, session recap and idle compaction.
5. Save a handover and wait for the reset (Claude Code can continue automatically on recent versions, or via `/rate-limit-options`), use usage credits (`/usage-credits`), or move to a bigger plan.

</details>

## Quick reference

| Command | Purpose |
| --- | --- |
| `/usage` (`d` / `w`) | Plan bars, breakdown, recommendations, loops |
| `/clear`, `/rename`, `/resume` | Fresh context; find sessions later |
| `/compact <focus>` | Keep what matters when compacting |
| `/model`, `/effort` | Model and effort (choose at the start) |
| `/mcp` | Turn off unused servers |
| `/doctor prompt-audit` | Trim `CLAUDE.md` |
| `/rate-limit-options` | Choose to wait and continue after a limit |
| `/usage-credits` | Manage usage credits |

## Sources

**Official docs:**

- [Manage costs effectively](https://code.claude.com/docs/en/costs.md): `/usage` and its breakdown, limit messages, ways to reduce token usage, background token usage, usage credits, waiting for a reset

**Primary syllabus:** "Making the Pro plan last". The syllabus describes a 5-hour session limit and a weekly limit for Pro, shared with the Claude app; the costs page states those windows only for Team and Enterprise seats, so check claude.com/pricing for your plan.

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Phase 10 overview](../README.md) · [⬆ Phase 10](../README.md) · [Daily habits ➡](../02-daily-habits/README.md)
