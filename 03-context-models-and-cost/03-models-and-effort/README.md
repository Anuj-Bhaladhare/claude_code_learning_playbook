# 3.3 Models and effort

> **Phase 3 · Context, models, effort and cost** · Step 3 of 5
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- Two dials control quality, speed and cost: the **model** (which Claude) and the **effort level** (how much it reasons).
- At the time of writing, the default model on Pro and higher plans is **Opus 5.5**: *"the recommended starting point for most coding."* **Sonnet** *"suits lighter, well-scoped tasks"* and costs less; **Haiku** is for simple tasks and simple subagents.
- Effort levels are `low`, `medium`, `high`, `xhigh` and `max`. The 5.5 models default to **`medium`**, which is right for everyday work with a clear scope. Raise it for subtle bugs; lower it for quick back-and-forth.
- Put **`ultrathink`** in one prompt for deeper reasoning on that turn only. Phrases like "think hard" are just ordinary text.
- Choose model and effort **at the start of a session** (`/model`, `/effort`); switching models mid-session breaks the cache ([3.2](../02-prompt-caching/README.md)).

## What it is

**In plain English:** the model is *who* does the work; effort is *how hard they think* before acting. A senior engineer on a quick rename doesn't need to think deeply; a mid-level engineer on a subtle concurrency bug should think a lot. You pick both per job.

**Models** (from Model configuration; you first met these in [0.1](../../00-how-claude-code-works/01-what-is-claude-code/README.md)):

| Alias | What the docs say it's for |
| --- | --- |
| `opus` | "the recommended starting point for most coding and other complex, multi-step work" |
| `sonnet` | "suits lighter, well-scoped tasks"; costs less than Opus |
| `haiku` | "the fast and efficient Haiku model for simple tasks" |
| `fable` | "your hardest and longest-running tasks" |
| `opusplan` | Opus in plan mode, then Sonnet to carry out the plan |
| `default` | Your account's default (Opus 5.5 on Pro, Max, Ultra, Team, Enterprise and the API) |

**Effort** (from the docs):

> "Effort levels control adaptive reasoning, which lets the model decide whether and how much to think on each step based on task complexity. Lower effort is faster and cheaper for straightforward tasks, while higher effort provides deeper reasoning for complex problems."

On Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable models, **thinking is always on**: *"You can't turn thinking off"* on them. Effort is the dial you control.

## Why it matters

This is cause 4 from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md): *"Claude got it right, but it took more time, tokens, or permission prompts than the task was worth."*

Two common patterns:

- **Over-spending:** `max` effort on everything "to be safe". Renames take minutes, and you hit plan limits mid-week. The docs warn `max` *"is prone to overthinking."*
- **Under-spending:** `low` effort on a subtle race condition. Claude makes a plausible fix that misses the edge case, and you spend an hour on corrections that one `high` turn would have avoided.

The defaults are good. The docs: *"The defaults are good enough to leave alone until a task costs more time, tokens, or interruptions than it should."* The skill is recognising when to move the dials, and moving them at the right moment.

## How it works

### Choosing a model

| Task | Model | Why |
| --- | --- | --- |
| Most coding: features, bugs, refactors | `opus` (the default) | The docs' recommended starting point |
| Routine, well-scoped work: small edits, simple scripts, docs | `sonnet` | "Sonnet costs less on routine work" (Best practices) |
| Simple subagent jobs: search, summarise, classify | `haiku` (in the subagent's definition) | "Haiku is a good fit for subagents doing simple jobs" |
| Very hard or long-running problems | `fable` | The docs' alias for "your hardest and longest-running tasks" |

**How to set the model** (priority from highest):

1. `/model <alias>` during a session, or `/model` for the picker (`Enter` saves as default; `s` = this session only)
2. `claude --model <alias>` at startup
3. `ANTHROPIC_MODEL` environment variable
4. `model` in a settings file
5. `ANTHROPIC_DEFAULT_MODEL` (default for new sessions)

**Subagents and the model:** subagents that inherit the main model follow your `/model` choice. To keep a custom subagent on a smaller model, set `model` in its definition (Phase 7).

### Choosing an effort level

From the docs' "Choose an effort level" table:

| Level | Use for |
| --- | --- |
| `low` | "Quick exchanges where you review each result, such as brainstorming, a first sketch, or a small change like a rename" |
| `medium` | The default on the 5.5 models; "fits day-to-day engineering work with a clear scope" |
| `high` | "Work where verification matters or edge cases are likely, such as fixing a bug in an existing codebase" |
| `xhigh` | "Deeper reasoning at higher token spend" |
| `max` | "Hard problems you want Claude to work through without you, such as finding security vulnerabilities." Prone to overthinking; *"test before adopting it broadly"* |

**Defaults:** Fable 5.2, Opus 5.5, Sonnet 5.5 and Haiku 5.5 default to **`medium`**.

### Setting effort

| How | Scope |
| --- | --- |
| `/effort` | Opens a slider. `Enter` saves the level as your default for this model; `s` applies it to this session only. |
| `/effort <level>` | Sets a level directly (saved as default for this model) |
| `/effort status` | Shows the current level |
| `/effort auto` | Clears your saved level for the model |
| `claude --effort <level>` | One session |
| `CLAUDE_CODE_EFFORT_LEVEL` | Environment variable; takes precedence over everything |

Saved levels are stored **per model** (under `modelSettings` in your user settings). A change applies from your next message. `max` lasts for the current session only, unless you set it with the environment variable.

### `ultrathink`: one hard question

> "Include `ultrathink` anywhere in your prompt to request deeper reasoning on that turn without changing your session effort setting."

In the terminal (v2.1.311+), it also raises that turn to `xhigh`, and the word is shown in rainbow colours when it applies. Use it when one question in an otherwise normal session needs a deep look:

```text
ultrathink: why could two concurrent refresh-token requests both succeed in src/auth/refresh.ts?
```

And the opposite: *"think", "think hard" and "think more"* are *"passed through as ordinary prompt text"*. They're not keywords.

### `ultracode` (advanced)

`/effort ultracode` turns on a setting where Claude *"plans a dynamic workflow for each substantive task at any effort level."* It uses many more tokens; you'll meet dynamic workflows in Phase 7.

### Context window per model

Fable models, Sonnet 5 and later, Haiku 5.5 and Opus 4.7 and later have a **1M-token window by default**. Older models such as Opus 4.6 and Sonnet 4.6 need a `[1m]` suffix (e.g. `/model opus[1m]`), depending on your plan. Haiku 5.5 *"costs more per token on prompts longer than 100K tokens."* See [3.1](../01-the-context-window/README.md) for when compaction starts.

### Switching mid-session: the cache cost

Switching **model** recomputes the whole context ([3.2](../02-prompt-caching/README.md)). Changing **effort** keeps the cache on Fable 5.1+, Opus 5.5, Sonnet 5.5 and Haiku 5.5, but breaks it on most other models. The docs' habit: *"Pick your model and effort level at the top of a session."*

## Hands-on example

Use your practice project. Commit first.

**1. Check your current settings.**

```text
/model
```

Note the current model (press `Esc` to leave the picker unchanged). Then:

```text
/effort status
```

**2. Same task at `low` and `high`.** Pick a small but real task, such as *"add input validation to the signup handler and a test for invalid emails"*.

Start a fresh session:

```bash
claude --effort low
```

Give the task. When it's done, note:
- the time it took;
- the quality (edge cases handled? did the test run?);
- `/usage`.

Then `git stash`, and repeat in a new session started with `claude --effort high`. Compare the three notes side by side (the syllabus exercise).

**3. Use `ultrathink` for one question.** In a normal session:

```text
ultrathink: what are the ways the signup flow could create two accounts for the same email?
```

Notice the deeper answer, and that `/effort status` is unchanged afterwards.

**4. Choose a model for a routine job.** Start a session on Sonnet for something routine, such as updating a README section:

```bash
claude --model sonnet
```

Compare the result and `/usage` with what you'd expect from Opus. Decide whether Sonnet is good enough for this kind of task.

## Use cases

| Situation | Model + effort |
| --- | --- |
| Brainstorming names, a first sketch, a rename | default model, `low` |
| Everyday feature with a clear spec | `opus`, `medium` (the defaults) |
| Bug in old code with likely edge cases; schema changes | `opus`, `high` or `xhigh` |
| One hard question in a normal session | `ultrathink` in that prompt |
| Security review you'll let run on its own | `max` (test first) |
| Routine docs or config tweaks | `sonnet`, `medium` |
| A subagent that searches and summarises | `haiku` in the subagent definition |

## Common mistakes

- **Always using `max`** → slow, expensive and prone to overthinking. **Fix:** default to `medium`; raise it per task.
- **Writing "think harder" in prompts** → it's ordinary text. **Fix:** use `/effort` or `ultrathink`.
- **Switching model mid-task to compare** → cache miss and lost focus. **Fix:** decide at the start; compare in separate sessions.
- **`/model sonnet` for one quick task and forgetting** → it's saved as your default for new sessions. **Fix:** use `s` in the picker for this session only, or `claude --model sonnet` for one launch.
- **Assuming a bigger model fixes unclear prompts** → missing information is cause 1, not a model problem. **Fix:** improve the prompt and context first ([0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md)).

## Senior-engineer tips

- **Leave defaults alone until they cost you.** Opus 5.5 at `medium` is a strong default. Tune only when `/usage` or quality tells you to.
- **Raise effort for verification-heavy work, not for "important" work.** Effort helps where edge cases are easy to miss. A big but mechanical task doesn't need it.
- **Use per-model saved levels.** Effort is saved per model, so you can keep Opus at `medium` and Sonnet at a level that suits your routine tasks.
- **Push cheap work down.** Subagents on Haiku for search and summaries, Sonnet for routine work, and Opus where judgment matters.
- **Write down what worked.** After a week, your usage log ([3.4](../04-managing-costs/README.md)) will show which model and effort fit which tasks in *your* project.

## Try it yourself

- [ ] Do the same small task at `/effort low` and `/effort high`, and compare quality, time and `/usage` (the syllabus exercise for this phase). *(done when: three columns of notes in `NOTES.md`)*
- [ ] Use `ultrathink` for one genuinely hard question this week. *(done when: you've judged whether it helped)*
- [ ] Do one routine task on Sonnet. *(done when: you've decided whether Sonnet is enough for that kind of task)*
- [ ] Set your preferred default effort for your main model with `/effort` + `Enter`. *(done when: `/effort status` in a new session shows it)*

## Check your understanding

1. What's the docs' recommended starting model for most coding, and when is Sonnet a good fit?
2. What's the default effort on Opus 5.5, and what is each of `low` and `high` for?
3. What does `ultrathink` do, and does it change your session's effort setting?
4. Does writing "think hard" in a prompt do anything special?
5. Which breaks the cache on Opus 5.5: switching to Sonnet, or changing effort?

<details>
<summary>Answers</summary>

1. Opus. Sonnet suits lighter, well-scoped tasks and costs less.
2. `medium`. `low` is for quick exchanges you review each time (brainstorming, sketches, renames); `high` is for work where verification matters or edge cases are likely, such as fixing a bug in existing code.
3. It requests deeper reasoning on that one turn (and raises that turn to `xhigh` in the terminal on recent versions). It doesn't change the session's effort setting.
4. No. It's passed through as ordinary prompt text.
5. Switching to Sonnet. Each model has its own cache. Changing effort keeps the cache on Opus 5.5.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| `/model` / `/model <alias>` | Picker / switch model (saved as default) |
| `s` in the `/model` picker | Switch for this session only |
| `claude --model <alias>` | Model for one launch |
| `/effort` / `/effort <level>` | Slider / set effort (saved per model) |
| `/effort status`, `/effort auto` | Show level; clear saved level |
| `claude --effort <level>` | Effort for one session |
| `CLAUDE_CODE_EFFORT_LEVEL` | Effort via environment (highest priority) |
| `ultrathink` in a prompt | Deeper reasoning for that turn |
| `low` · `medium` · `high` · `xhigh` · `max` | Effort levels (5.5 models default to `medium`) |
| `opus` · `sonnet` · `haiku` · `fable` · `opusplan` | Model aliases |

## Sources

**Official docs:**

- [Model configuration](https://code.claude.com/docs/en/model-config.md): aliases, setting the model, effort levels and defaults, `/effort`, `ultrathink`, extended thinking, context windows, `opusplan`, subagent models
- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Change the model and effort", when defaults are good enough
- [How Claude Code uses prompt caching](https://code.claude.com/docs/en/prompt-caching.md): switching models vs changing effort
- [Commands](https://code.claude.com/docs/en/commands.md): `/model` saves as default

**Video companion (Udemy):** lecture 67 (Claude Models). Lecture 14 (Claude Model Overview) gives background.

---

[⬅ Prompt caching](../02-prompt-caching/README.md) · [⬆ Phase 3](../README.md) · [Managing costs and usage ➡](../04-managing-costs/README.md)
