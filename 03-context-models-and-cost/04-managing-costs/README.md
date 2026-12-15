# 3.4 Managing costs and usage

> **Phase 3 · Context, models, effort and cost** · Step 4 of 5
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Claude Code *"charges by API token consumption."* On Pro, Max and Ultra, usage is included in your subscription but limited; with an API key you pay per token.
- **`/usage`** (aliases `/cost`, `/stats`) is your dashboard:
  - the session's cost or token counts;
  - the prompt-cache line;
  - on subscriptions, a **breakdown** of what used your plan (skills, subagents, plugins, MCP servers);
  - **recommendations** for habits behind 10% or more of your usage. Press `f` to apply some of them.
- The biggest savings come from habits you already know: **`/clear` between tasks**, `/compact <focus>`, the **right model and effort**, **subagents for verbose work**, a **short `CLAUDE.md`**, fewer idle MCP servers, and **specific prompts**.
- Some things use tokens **in the background**: `/loop`, background tasks, goal check-ins, subagents, teammates and prompt suggestions.
- The docs' enterprise figure for context: an average of about **$13 per developer per active day**, and under $30 per active day for 90% of users.

## What it is

**In plain English:** this step is about the meter. Everything Claude reads, writes and thinks is counted in tokens. You want to know what's running up the meter, and which habits turn it down without making Claude worse.

From the official docs:

> "Claude Code charges by API token consumption."

| Billing | What it means for you |
| --- | --- |
| **Pro, Max, Ultra** | Usage is included in your subscription, within plan limits. The dollar figure in `/usage` "isn't relevant for billing purposes"; the plan usage bars are. |
| **Team, Enterprise** | Each member draws from a per-seat allowance that resets on a **rolling five-hour window and a weekly window**, shared with Claude chat and Cowork. |
| **API key / Console** | Billed per token; `/usage` shows an estimated cost. |
| **Cloud providers** | Billed through Bedrock, Google Cloud or Foundry. |

For scale, the docs give this for enterprise deployments: *"the average cost is around $13 per developer per active day and $150-250 per developer per month, with costs remaining below $30 per active day for 90% of users."*

## Why it matters

Most people discover cost problems the hard way: a limit message on Wednesday afternoon, in the middle of a task. The cause is rarely one big mistake. It's small habits repeated all day: one session kept open across five tasks, a 400-line `CLAUDE.md` loaded on every request, four MCP servers connected "just in case", `high` effort on renames.

This is cause 4 from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md). The fix is measurement first: *"When that happens, run `/usage` in the session to see where it went."*

## How it works

### `/usage`: the dashboard

| Part | What it shows |
| --- | --- |
| **Session** (API users) | Estimated cost, API and wall-clock duration, code changes, usage by model (input, output, cache read, cache write) |
| **Prompt cache (main)** | Share of input tokens from cache, misses, warm/cold, sometimes a likely cause ([3.2](../02-prompt-caching/README.md)) |
| **Plan usage breakdown** (Pro, Max, Ultra, Team, Enterprise) | Percentages for skills, subagents, plugins and individual MCP servers; press `d` or `w` to switch between the last 24 hours and 7 days |
| **Recommendations** | One per row, for behaviours *"behind 10% or more of your recent usage"*, including long context and cache misses, e.g. `25%  Trim ~/code/api/CLAUDE.md · 49k tokens per request` |
| **Loops** | Rows for heavy `/loop` or scheduled tasks, with how often they ran and tokens per run |

The percentage on a recommendation is how much of your usage it **applies to**, not the saving. When the footer shows a hint like `f to fix 2 of 3`, press `f`. Some fixes are applied directly; for others, Claude shows you each change first.

The spinner also shows a live token count for the current turn, such as `↓ 5.5k tokens`.

### Ways to reduce usage

From the docs' "Reduce token usage" section:

| Technique | How | Covered in |
| --- | --- | --- |
| **Clear between tasks** | *"Use `/clear` to start fresh when switching to unrelated work."* `/rename` first so you can `/resume` later. | [3.1](../01-the-context-window/README.md) |
| **Compact with a focus** | `/compact Focus on code samples and API usage`, or a `# Compact instructions` section in `CLAUDE.md` | [3.1](../01-the-context-window/README.md) |
| **Choose the right model** | *"Start with Opus for most coding... and switch to Sonnet, which costs less than Opus, for lighter, well-scoped tasks."* Subagents: `model: haiku`. | [3.3](../03-models-and-effort/README.md) |
| **Lower effort where it fits** | `/effort low` for quick back-and-forth | [3.3](../03-models-and-effort/README.md) |
| **Reduce MCP overhead** | Check `/context`; *"Prefer CLI tools when available"* (`gh`, `aws`, `gcloud`); disable unused servers in `/mcp` | Phase 6 |
| **Code intelligence plugins** | Fewer file reads to find symbols in typed languages | Phase 6 |
| **Hooks and skills** | e.g. a hook that trims test output to the last 100 lines; a skill that gives project context without exploration | Phase 6 |
| **Move instructions from `CLAUDE.md` to skills** | *"Aim to keep CLAUDE.md under 200 lines by including only essentials."* | [2.1](../../02-memory-and-configuration/01-claude-md/README.md) |
| **Delegate verbose work to subagents** | Keeps output out of your context. *"The subagent's own requests still draw on your usage."* | Phase 7 |
| **Write specific prompts** | *"Specific requests like 'add input validation to the login function in auth.ts' let Claude work efficiently."* | [0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md) |
| **Work efficiently on complex tasks** | Plan mode first; `Esc` to stop drift; `/rewind`; give verification targets; test incrementally | Phase 4 |

**Agent teams** are a special case: the docs say they *"use approximately 7x more tokens than standard sessions when teammates run in plan mode."* Phase 7 covers when that's worth it.

### Background usage

Some things use tokens while you're not typing:

- `/loop` and session-scoped scheduled tasks firing while you're idle;
- background command check-ins (stop them from `/tasks`);
- goal check-ins (`/goal`, Phase 4);
- subagents, workflows and active agent teammates;
- prompt suggestions after each response (mostly cache reads; skipped near your limits);
- session recap and idle compaction;
- `/compact` itself, which is one large request.

The cheapest action of all: *"When you want a fresh start... `/clear` costs nothing."*

### When you hit a limit

On recent versions, Claude Code can *"wait and continue the interrupted task automatically after the reset"*; cancel the wait with `Esc` on an empty prompt. Other options:
- `/rate-limit-options` shows ways to keep working;
- `/usage-credits` manages usage credits (paid usage beyond your plan; requires a claude.ai sign-in);
- if you regularly run out, consider a higher plan.

Also see the Pro-plan advice in [10.1](../../10-habits-and-reference/01-making-your-plan-last/README.md).

### For teams (a quick look)

| Setup | Where to see spend | Where to cap it |
| --- | --- | --- |
| Team / Enterprise | Organization analytics | Admin settings |
| Claude Console (API) | Console Cost page | Workspace spend limits |
| Cloud providers | Cloud billing console | Budget controls |

For per-user, near-real-time metrics, the docs point to **OpenTelemetry export**.

## Hands-on example

**1. Read your dashboard.** In any session:

```text
/usage
```

Find:
- your plan usage bars (or the session cost, with an API key);
- the `Prompt cache (main)` line;
- the breakdown (press `d`, then `w`);
- any recommendations.

**2. Act on one recommendation.** If there's a recommendation row, read it and decide whether it's right. If the footer offers `f to fix`, press `f` and review each change before accepting it.

**3. Find your biggest context item.**

```text
/context
```

If `CLAUDE.md`, memory or MCP tools are large, note what you could trim.

**4. Start a one-week usage log.** Copy [examples/usage-log.md](examples/usage-log.md) into your practice project's notes. At the end of each session, add one row: task, model, effort, duration, how much the plan bar moved, and what drove the cost. Use `/usage` before and after.

**5. End-of-week review.** Fill in the review section of the log: your two most expensive habits, and one change for next week.

## Use cases

| Situation | What to check or do |
| --- | --- |
| You hit your limit mid-week | Usage log + `/usage` breakdown (7 days): which sessions, skills or MCP servers dominate? |
| `/usage` flags a long-context recommendation | `/clear` more often; trim `CLAUDE.md`; delegate big reads |
| `/usage` shows cache misses | Stop switching models mid-session; compact while warm ([3.2](../02-prompt-caching/README.md)) |
| An MCP server shows a big share | Disconnect it when unused, or use its CLI instead |
| A `/loop` row is expensive | Lengthen its interval or stop it |
| API bill too high for the team | Console spend limits; OpenTelemetry for per-user metrics |

## Common mistakes

- **Never opening `/usage`** → you learn about limits from an error message. **Fix:** check it daily for the first few weeks.
- **Treating every recommendation as a must** → some don't fit your work. **Fix:** read the row; the percentage is the share it applies to, not the saving.
- **Forgetting background work** → a `/loop` or a goal keeps spending while you're away. **Fix:** `/tasks` before you leave; stop what you don't need.
- **Connecting many MCP servers "just in case"** → overhead in every session. **Fix:** connect what you use; prefer installed CLIs.
- **Saving tokens by being vague** → short, vague prompts cause rework, which costs more. **Fix:** specific prompts are the cheapest prompts.

## Senior-engineer tips

- **Measure before optimising.** One week of logs beats any list of tips. Your two most expensive habits are probably not the ones you'd guess.
- **Cost and quality usually move together.** Focused context, specific prompts and the right effort make Claude both cheaper and better. Look for those wins first.
- **Push cost down the stack.** Hooks that trim output, skills that replace exploration, Haiku subagents for simple jobs: these structural fixes keep saving every day.
- **Budget for background work deliberately.** `/loop`, goals, teams and `/ship` watches (Phase 5) are powerful, and they spend while you're away. Turn them on on purpose, and off when done.
- **For teams, make usage visible.** Spend reports or OpenTelemetry dashboards turn cost from a surprise into a normal engineering metric.

## Try it yourself

- [ ] Keep a one-week usage log (task, model, effort, share of limit) and find your two most expensive habits (the syllabus exercise for this phase). *(done when: the review section is filled in)*
- [ ] Apply one `/usage` recommendation, or write down why you rejected it. *(done when: decision recorded)*
- [ ] Disconnect one MCP server or skill you didn't use this week. *(done when: `/context` shows less overhead)*
- [ ] Before leaving for the day, check `/tasks` and stop any background work you don't need. *(done when: it's a habit for five days)*

## Check your understanding

1. On a Pro plan, is the dollar figure in `/usage` what you pay? What should you look at instead?
2. What does the percentage on a `/usage` recommendation mean?
3. Name four techniques from the docs that reduce token usage.
4. Name three things that use tokens in the background.
5. What does the docs' enterprise data say about typical daily cost?

<details>
<summary>Answers</summary>

1. No. Usage is included in the subscription, so the dollar figure "isn't relevant for billing purposes". Look at the plan usage bars and the breakdown.
2. How much of your recent usage the recommendation applies to, not how much you'd save.
3. Any four: `/clear` between tasks; `/compact` with a focus; choose the right model; lower effort where it fits; reduce MCP overhead; code intelligence plugins; hooks and skills; move instructions from `CLAUDE.md` to skills; delegate verbose work to subagents; specific prompts; plan mode for complex tasks.
4. Any three: `/loop` and scheduled tasks; background command check-ins; goal check-ins; subagents, workflows and teammates; prompt suggestions; session recap and idle compaction; `/compact`.
5. About $13 per developer per active day on average, $150–250 per month, and under $30 per active day for 90% of users.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/usage` (`/cost`, `/stats`) | Cost, cache, plan breakdown, recommendations |
| `d` / `w` in `/usage` | Last 24 hours / last 7 days |
| `f` in `/usage` | Apply recommended fixes |
| `/context` | What's using context |
| `/clear`, `/compact <focus>` | The two biggest everyday savings |
| `/mcp` | Disable unused MCP servers |
| `/tasks` | Find and stop background work |
| `/rate-limit-options`, `/usage-credits` | Options at a limit; manage usage credits |

## Sources

**Official docs:**

- [Manage costs effectively](https://code.claude.com/docs/en/costs.md): tracking costs, `/usage`, plan usage breakdown, recommendations, organization costs, reducing token usage, background token usage, usage credits
- [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): cache statistics in `/usage`
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Change a default", run `/usage` to see where it went
- [Interactive mode](https://code.claude.com/docs/en/interactive-mode.md): waiting for a usage limit to reset

**Video companion (Udemy):** lectures 74 (Commands: Cost and Context) and 84 (How to Manage Tokens and Reduce Usage Costs).

---

[⬅ Models and effort](../03-models-and-effort/README.md) · [⬆ Phase 3](../README.md) · [Output styles ➡](../05-output-styles/README.md)
