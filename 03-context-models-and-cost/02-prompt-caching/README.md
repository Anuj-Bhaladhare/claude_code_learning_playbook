# 3.2 Prompt caching

> **Phase 3 · Context, models, effort and cost** · Step 2 of 5
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~15 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Every turn re-sends the whole context. **Prompt caching** lets the API reuse the unchanged **start** of the request, so repeated context is billed at a lower cached rate and processed faster.
- The match is **exact**: *"a change anywhere in the prefix recomputes everything after it."*
- **Lifetime:** on a Claude subscription, the main conversation's cache lasts **one hour**. With an API key, a cloud provider or usage credits past your plan, it's **five minutes**. Each cache hit resets the timer.
- **Breaks the cache:** switching models, turning on fast mode, compacting, adding or removing tool definitions in some setups, and upgrading Claude Code. **Keeps it:** editing files, editing `CLAUDE.md`, changing permission mode or output style, and invoking skills. On the 5.5 models, changing effort also keeps it.
- Habit from the docs: *"Pick your model and effort level at the top of a session, then save `/compact` for natural breaks between tasks."*

## What it is

**In plain English:** imagine re-reading a 300-page book from page 1 every time someone asks you a question about the latest page. Caching is a bookmark: if the first 299 pages are exactly the same as last time, the API skips straight to the new part. You pay a reduced rate for the pages it skipped.

From the official docs: each turn is a new API request, and the model keeps no memory between requests, so Claude Code re-sends the full context. Caching lets the API reuse the unchanged start of that request (the **prefix**) instead of reprocessing it.

Claude Code orders the request from least to most likely to change, so as much as possible stays cacheable:

| Layer | Contains | Changes when |
| --- | --- | --- |
| 1. System prompt | Core instructions, tool definitions | The set of loaded tool definitions changes |
| 2. Project context | `CLAUDE.md`, auto memory, unscoped rules | Session start, or after `/clear` or `/compact` |
| 3. Conversation | Your messages, Claude's replies, tool results | Every turn (new turns are appended at the end) |

Because new turns are **added at the end**, the earlier part of the conversation stays cacheable turn after turn.

## Why it matters

Caching is why long sessions are affordable at all, and why a few habits matter so much.

Two developers have the same 150K-token session. The first works steadily: each turn reads almost everything from cache. The second switches model twice "to compare", turns on fast mode halfway through, and comes back after lunch with an API key (five-minute cache). Each of those events makes the next request **recompute the whole context at full price**. Same work, very different bill, and slower turns too.

On a subscription you don't see dollars, but cache misses use more of your plan limits. Switching models mid-session breaks the cache, and once the cache expires, the next turn is processed at the full input rate.

## How it works

### Cost: reads, writes and misses

The docs describe the billing in words (see the Anthropic pricing page for numbers):
- **Cache reads** are billed *"at the model's cached token rate, below the standard input rate."*
- **Cache writes** (storing the prefix) cost more than reads, and one-hour writes cost more than five-minute writes.
- **Uncached input** is billed at the full input rate.

### Lifetime (TTL)

| Request | Default lifetime |
| --- | --- |
| Main conversation, **Claude subscription** within plan usage | **One hour** |
| Main conversation, API key, cloud provider, or usage credits past the plan limit | Five minutes |
| Subagents, workflows, compaction and other helper requests | Five minutes (some server-controlled helpers get one hour on a subscription) |

*"Each request that hits the cache resets the timer, so the cache stays warm as long as you keep working."* After a longer gap, the next request recomputes the full input, so the first turn back is slower and costs more.

You can choose lifetimes with `promptCacheTtl` (main conversation) and `subagentPromptCacheTtl` (subagents), each `5m` or `1h`. The docs' advice on turning caching off entirely: *"For normal use, leave caching enabled."*

### What breaks the cache

From the docs' "Actions that invalidate the cache":

| Action | Effect |
| --- | --- |
| **Switching models** | *"Each model has its own cache. Switching models recomputes the entire request even when the content is identical."* |
| **Turning on fast mode** | Fast and standard speed keep separate caches; the first enable bills the whole conversation as a cache write |
| **Compacting** | *"This invalidates the conversation layer"* (the history is replaced by a summary) |
| **Adding or removing MCP tool definitions** | Only when tools are loaded up front; with deferred tools (the usual setup), servers connecting or disconnecting don't disturb the cache |
| **Denying a whole tool** (e.g. a bare `Bash` deny) | Only when tool search is unavailable or disabled |
| **Changing effort** | Breaks it on most models, **but not** on Fable 5.1+, Opus 5.5, Sonnet 5.5 and Haiku 5.5 |
| **Many images** | Removing old images recomputes from the earliest affected message |
| **Upgrading Claude Code** | The first conversation after an upgrade builds its cache from scratch |

### What keeps the cache

| Action | Why it's safe |
| --- | --- |
| Editing files in your repo | File contents enter as new tool results at the end |
| Editing `CLAUDE.md` mid-session | *"Claude Code reads these files at session start"*, so the cached prefix stays intact. (Your edit applies after `/clear`, `/compact` or a restart.) |
| Changing permission mode | *"mode changes are cache-safe"* (except `opusplan`, which switches model) |
| Changing output style | Keeps the cache |
| Invoking skills and commands, `/recap` | Added at the end |
| `/rewind` | *"Rewinding truncates back to a prefix that is already cached."* |

### What `/compact` costs

Compaction sends a separate summarisation request containing the system prompt, tools and the history being summarised.

- **Cache warm** (mid-session): it *"costs a fraction of what the context size suggests"*.
- **Cache expired** (e.g. resuming an old session): the history is processed uncached. *"This is why `/compact` costs the most when you resume an old session."*

After compaction, the project layer is rebuilt from disk and the next turn rebuilds the conversation cache for the shorter history.

### Seeing your cache

- **`/usage`:** after the first response, a `Prompt cache (main)` line shows the hit ratio, the misses, and whether the cache is warm right now, e.g. `warm (1h TTL, last activity 40s ago)`. It may name a likely cause, such as `likely cause: tool definitions changed`.
- **VS Code:** a prompt-cache clock in the prompt box counts down the remaining lifetime ([1.2](../../01-install-interfaces-sessions/02-vs-code-and-desktop/README.md)).
- **Scripts:** `claude -p "hello" --output-format json` reports `usage.cache_creation` details.

### Habits that follow

1. **Choose model (and fast mode) at the start** of a session, not halfway through.
2. **Compact at natural breaks** while the cache is warm, not after a long pause.
3. **Use `/rewind` to abandon a path** instead of correcting forward; it returns to an already-cached prefix.
4. **After a long break,** consider whether `/clear` and a fresh prompt is cheaper than continuing a huge cold session.
5. **Don't edit `CLAUDE.md` and expect it to apply right away.** It's read at session start; `/clear` or restart to pick it up.

## Hands-on example

Use your practice project with a fresh session.

**1. Warm the cache.**

```text
Read the main source files of this project and summarise the architecture in 10 lines.
```

Ask two short follow-up questions. Then run:

```text
/usage
```

**What you should see:** a `Prompt cache (main)` line with a high share of input tokens from cache and `warm` status.

**2. Break it on purpose: switch model.**

```text
/model sonnet
```

Ask another short follow-up, then run `/usage` again. **What you should see:** a new miss; the whole context was recomputed for the new model. Switch back to your usual model with `/model` (another miss). `/model <name>` also saves the choice as your default for new sessions, so make sure you end on the model you want. The lesson: **pick the model at the start**.

**3. Show that `CLAUDE.md` edits don't break it (or apply).** Add a harmless line to `CLAUDE.md`, such as `- Answer in British English.`, and ask a question. Check `/usage`: no new miss. Does Claude follow the new line? Probably not yet, because `CLAUDE.md` is read at session start. Run `/clear` and ask again: now it applies. Remove the line afterwards.

**4. Compare `/compact` warm vs cold** (optional, if you have time). Compact a long session right after working, and note how quickly it finishes. On another day, resume an old session with `claude --resume` and compact it immediately; it'll take longer, because the cache has expired.

## Use cases

| Situation | What to do |
| --- | --- |
| You want a stronger model for a hard sub-problem | Start a **new** session on that model for that sub-problem, rather than switching mid-session |
| Big refactor ahead after a long debugging stretch | `/compact <focus>` now, while the cache is warm |
| Returning after a long lunch to a huge session | Weigh `/clear` + a written summary against continuing cold |
| You need fast mode for a demo | Turn it on at the start of the session |
| You updated `CLAUDE.md` and want it active | `/clear` (or `/compact`, or restart) |
| A session got expensive and you don't know why | `/usage` → the cache line and any "likely cause" |

## Common mistakes

- **Switching models to "compare answers"** → each switch recomputes everything. **Fix:** compare in separate sessions, or decide at the start.
- **Compacting an old, cold session first thing** → the most expensive kind of compaction. **Fix:** compact at breaks while working; for old sessions consider `/clear` and a fresh start.
- **Expecting a `CLAUDE.md` edit to apply mid-session** → it doesn't until reload. **Fix:** `/clear` or restart.
- **Assuming API-key sessions keep the cache for an hour** → they get five minutes by default. **Fix:** keep working steadily, or set `promptCacheTtl` deliberately.
- **Turning caching off to "fix" something** → every turn pays full price. **Fix:** leave it on; find the real cause with `/usage`.

## Senior-engineer tips

- **Treat a session's model as fixed.** Choose it for the task up front ([3.3](../03-models-and-effort/README.md)). Changing it is a new session in disguise, so make it a real one.
- **Append, don't rewrite.** Caching rewards conversations that grow at the end. Rewinding to a cached point is cheap; changing the top of the request is expensive.
- **Keep tools stable.** MCP servers and tool denies can affect the top layer in some setups. Configure them before a session, not during it.
- **Watch the "likely cause" hints.** `/usage` often tells you exactly which habit is costing you.
- **Explain caching to your team.** "Don't switch models mid-session" and "compact at breaks" are two of the cheapest cost wins there are.

## Try it yourself

- [ ] Find the `Prompt cache (main)` line in `/usage` and explain each part of it. *(done when: you can say what hit ratio and warm/cold mean)*
- [ ] Reproduce a cache miss by switching models. *(done when: you've seen the miss count go up)*
- [ ] Confirm that a mid-session `CLAUDE.md` edit only applies after `/clear`. *(done when: you've seen both behaviours)*
- [ ] For one week, start each session by choosing model and effort, and never switch mid-session. *(done when: you've compared `/usage` with the week before)*

## Check your understanding

1. Which part of a request can be cached, and why does order matter?
2. How long does the main conversation's cache last on a subscription, and with an API key?
3. Name three actions that break the cache and three that keep it.
4. Why does `/compact` cost more when you resume an old session?
5. You edited `CLAUDE.md` mid-session. Did that break the cache? Does Claude see the change?

<details>
<summary>Answers</summary>

1. The unchanged start (prefix) of the request. The match is exact, so a change anywhere in the prefix recomputes everything after it; Claude Code puts the most stable content first.
2. One hour on a subscription (within plan usage); five minutes with an API key, cloud provider or usage credits past the plan limit.
3. Break: switching models, turning on fast mode, compacting (also upgrading Claude Code, and on most models changing effort). Keep: editing repo files, editing `CLAUDE.md`, changing permission mode or output style, invoking skills, `/rewind`.
4. The cache has expired, so the summarisation request processes the whole history at the uncached rate.
5. No, it didn't break the cache, because `CLAUDE.md` is read at session start. For the same reason, Claude doesn't see the change until `/clear`, `/compact` or a restart.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/usage` → `Prompt cache (main)` | Hit ratio, misses, warm/cold, likely cause |
| 1 hour / 5 minutes | Main-conversation cache lifetime: subscription / API key |
| `promptCacheTtl`, `subagentPromptCacheTtl` | Choose `5m` or `1h` |
| Breaks cache | Model switch, fast mode on, compaction, upgrade, (effort on most models) |
| Keeps cache | File edits, `CLAUDE.md` edits, mode or style change, skills, `/rewind` |
| `/compact` at breaks | Cheapest while the cache is warm |

## Sources

**Official docs:**

- [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): cache organisation, actions that invalidate and keep the cache, resuming, lifetime, checking cache performance, `/compact` cost
- [Manage costs effectively](https://code.claude.com/docs/en/costs.md): `/usage` prompt cache statistics
- [Model configuration](https://code.claude.com/docs/en/model-config.md): models and effort

**Video companion (Udemy):** lecture 84 (How to Manage Tokens and Reduce Usage Costs).

---

[⬅ The context window](../01-the-context-window/README.md) · [⬆ Phase 3](../README.md) · [Models and effort ➡](../03-models-and-effort/README.md)
