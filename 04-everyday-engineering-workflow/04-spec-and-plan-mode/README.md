# 4.4 Specs and plan mode

> **Phase 4 · The everyday engineering workflow** · Step 4 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Spec first.** For anything non-trivial, let Claude interview you: *"Interview me until you could write the spec, then write it to SPEC.md."* Then **start a fresh session** to build from it.
- **Plan second.** In **plan mode**, Claude reads files and proposes a plan but doesn't edit files until you approve. Enter with `Shift+Tab` (until `⏸ plan mode on`), `claude --permission-mode plan`, or `/plan <task>` for one prompt.
- **Push back on the plan** before any code exists. At the approval prompt: **Yes, and use auto mode**, **Yes, manually approve edits**, or **No, keep planning**. `Ctrl+G` opens the plan in your editor.
- To leave plan mode at the approval prompt, press **`Esc` first**: `Shift+Tab` there *approves* the plan.
- The spec says **what** and **why**; the plan says **how**. Together they remove most "missing information" failures before they happen.

## What it is

**In plain English:** before a builder pours concrete, someone writes down what the building needs (the spec), and someone else draws how to build it (the plan). Changing a drawing is cheap; changing concrete isn't. With Claude Code, code is the concrete.

| | Spec (`SPEC.md`) | Plan (plan mode) |
| --- | --- | --- |
| Answers | **What** to build and **why**; what "done" means | **How**: which files, which approach, which tests |
| Written by | Claude, from **your** answers to its questions | Claude, from the spec and the code |
| Lives | A file in the repo | The session (and a plan file Claude Code reloads after compaction) |
| You do | Answer questions, read, correct, agree | Review, push back, approve |

## Why it matters

Cause 1 from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md): *"Claude built something different from what you had in mind."* Usually that's not Claude's fault. The decisions were never made.

- **Without a spec:** questions like "should display names be unique?" come up halfway through implementation, as corrections, after code exists.
- **With an interview:** they come up first, as multiple-choice questions.
- **Without a plan review:** you find out Claude chose to rewrite the auth middleware only when you read a 600-line diff.
- **With plan mode:** you see "I'll modify `middleware.ts`" in a ten-line plan and say "no, add a new handler instead". That's one message, and no code to throw away.

## How it works

### Part 1: the spec interview

From the Best practices page ("Brainstorm with Claude first"):

```text
I want to add rate limiting to the public API but haven't thought it through yet.
Interview me until you could write the spec, then write it to SPEC.md.
```

What happens, according to the docs:
- Claude *"comes back with multiple-choice questions"*;
- it *"keeps asking until the answers add up to a spec"*;
- then it writes `SPEC.md`.

Your part:

1. **Answer honestly**, including "I don't know yet". Claude can propose options for those.
2. **Read the spec.** Correct anything wrong. The "done when" section should be checkable by commands and observable results. A template is in [examples/SPEC.template.md](examples/SPEC.template.md).
3. **Start fresh.** The docs: *"start a fresh session to build from it, so the build begins with a clean context and a written definition of done."* Use `/clear`, or `/rename` the interview session first if you might want it later.

**When to skip it:** when you can already write the "done when" list yourself in a minute. Then write it straight into the prompt or a short `SPEC.md`.

### Part 2: plan mode

**What plan mode does** (from Choose a permission mode): Claude *"reads files, runs shell commands to explore, and writes a plan."* File edits are blocked until you approve. It's one of the permission modes from [2.6](../../02-memory-and-configuration/06-permission-modes/README.md).

**Entering plan mode:**

| How | When |
| --- | --- |
| `Shift+Tab` until `⏸ plan mode on` | Mid-session |
| `claude --permission-mode plan` | Start a session in plan mode |
| `/plan <task>` | Plan mode for one prompt, e.g. `/plan fix the auth bug` |
| `"defaultMode": "plan"` in `.claude/settings.json` | Make plan mode the default for a project |
| VS Code: choose **Plan** in the mode menu | The plan opens as a Markdown document you can comment on inline ([1.2](../../01-install-interfaces-sessions/02-vs-code-and-desktop/README.md)) |

**Asking for a good plan:**

```text
Read SPEC.md and plan the implementation. List: the files you'll change or create, the
approach for each, the tests you'll add (mapped to the "done when" items), and anything
you're unsure about or would ask me.
```

**Reviewing the plan: what to push back on.**

| Look for | Example pushback |
| --- | --- |
| Files you didn't expect to change | "Don't touch `middleware.ts`; add a separate handler." |
| A different pattern from the codebase | "Follow the pattern in `routes/projects.ts`." |
| New dependencies | "No new libraries; use the existing validator." |
| Missing tests or edge cases | "Add a test for the concurrent-request case from the spec." |
| Scope creep | "Leave the admin UI out; it's out of scope in SPEC.md." |
| Unstated assumptions | "You assumed Redis is available; it isn't in dev." |

**Approving.** When the plan is ready, you choose (from the docs):

| Option | Result |
| --- | --- |
| **Yes, and use auto mode** (or **Yes, auto-accept edits** if auto isn't available) | Approve; Claude implements in that mode |
| **Yes, manually approve edits** | Approve; you confirm each edit |
| **No, keep planning** | Send feedback; Claude revises the plan |

- **Edit the plan directly:** press `Ctrl+G` to open it in your text editor.
- **Start implementation with a clean context:** with the `showClearContextOnPlanAccept` setting turned on, the approval list gets a first option that approves and clears the planning context.
- **Leaving without approving:** press `Esc` first, then `Shift+Tab`. Pressing `Shift+Tab` at the approval prompt **approves** the plan.

**Plans survive compaction.** The plan from plan mode is reloaded from disk after compaction ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)).

### A model option: `opusplan`

The `opusplan` model alias *"uses `opus` during plan mode, then switches to `sonnet` for execution"* ([3.3](../../03-context-models-and-cost/03-models-and-effort/README.md)). It can save usage on long implementations. Remember that each plan/execute switch is a model switch for the cache ([3.2](../../03-context-models-and-cost/02-prompt-caching/README.md)).

### How spec and plan fit together

```mermaid
flowchart LR
    I["Session 1: interview<br/>→ SPEC.md"] --> C["/clear or new session"]
    C --> P["Session 2: plan mode<br/>read SPEC.md → plan"]
    P --> R{"You review"}
    R -->|No, keep planning| P
    R -->|Yes| B["Implement against<br/>the tests (4.5)"]
```

## Hands-on example

Use your practice project and a feature you actually want.

**1. Branch and interview.**

```bash
git switch -c feature/<name>
claude -n feature/<name>-spec
```

```text
I want <your feature in one sentence>. Interview me until you could write the spec,
then write it to SPEC.md. Use the structure in <path-to-playbook>/04-everyday-engineering-workflow/04-spec-and-plan-mode/examples/SPEC.template.md.
```

Answer the questions. **What you should see:** several rounds of multiple-choice questions, then a `SPEC.md`.

**2. Review the spec.** Open it. Check that every "done when" item is checkable. Fix anything that's wrong, either yourself or by asking Claude. Commit it:

```bash
git add SPEC.md && git commit -m "Add spec for <feature>"
```

**3. Fresh session in plan mode.**

```bash
claude -n feature/<name> --permission-mode plan
```

```text
Read SPEC.md and plan the implementation. List the files you'll change, the approach, the
tests mapped to each "done when" item, and anything you're unsure about.
```

**4. Push back.** Find at least one thing to change, choose **No, keep planning**, and give the feedback. Read the revised plan. Try `Ctrl+G` to edit it directly.

**5. Approve** with **Yes, manually approve edits** for now. You'll continue with test-first implementation in [4.5](../05-test-first-and-verification/README.md).

## Use cases

| Situation | Approach |
| --- | --- |
| Fuzzy feature request from a product manager | Interview → `SPEC.md` → share it with them for confirmation |
| Clear bug with a known cause | Skip the spec; quick plan (or none); test first |
| Big refactor | Plan mode with "list every file and why"; approve in stages |
| Change to risky code (auth, billing) | Spec + plan + **Yes, manually approve edits** |
| Exploring an unfamiliar codebase | Plan mode as a safe read-only exploration mode |
| Team wants design review before coding | Commit `SPEC.md` and the plan summary; review them in a PR |

## Common mistakes

- **Treating the interview as a formality** → vague answers become a vague spec. **Fix:** answer properly; say "I don't know" and ask for options when you're unsure.
- **Not reading `SPEC.md`** → Claude's assumptions become the spec. **Fix:** read it like a design doc and correct it before building.
- **Building in the interview session** → the context is full of discussion. **Fix:** `/clear` or a new session after the spec.
- **Approving the first plan** → you lose the cheapest place to correct course. **Fix:** push back on at least one point.
- **Pressing `Shift+Tab` at the approval prompt to leave** → it approves the plan. **Fix:** `Esc` first.

## Senior-engineer tips

- **Specs are for decisions; plans are for approaches.** If you're arguing about *what* during plan review, go back to the spec.
- **Make "done when" executable.** Each item should become a test, a command or an observable check. That's what makes step 5 of the loop work on its own.
- **Keep specs in the repo.** They help reviewers, future you and future Claude sessions understand *why* code exists. Link them from PRs.
- **Use plan mode as a safe default for unfamiliar work.** Reading and planning can't break anything; you choose when edits start.
- **Approve with the right mode.** Manual for risky code, acceptEdits or auto for well-specified work you'll review as a diff ([2.6](../../02-memory-and-configuration/06-permission-modes/README.md)).

## Try it yourself

- [ ] Write a `SPEC.md` for a real feature using the interview prompt. *(done when: every "done when" item is checkable and the spec is committed)*
- [ ] Get a plan in plan mode from a fresh session, and push back at least once before approving. *(done when: the approved plan differs from the first one)*
- [ ] Use `Ctrl+G` to edit one plan directly. *(done when: Claude worked from your edited plan)*
- [ ] Decide whether plan mode should be the default for your practice project, and set `defaultMode` if so. *(done when: decision recorded)*

## Check your understanding

1. What's the difference between a spec and a plan?
2. What does the docs' interview prompt ask Claude to do, and what should you do after `SPEC.md` is written?
3. Name three ways to enter plan mode.
4. What are the three options at the plan approval prompt?
5. How do you leave plan mode at the approval prompt without approving?

<details>
<summary>Answers</summary>

1. A spec says what to build and why, and what "done" means. A plan says how: which files, which approach, which tests.
2. Interview you (with multiple-choice questions) until it could write the spec, then write it to `SPEC.md`. Then start a fresh session to build from it.
3. Any three: `Shift+Tab` until `⏸ plan mode on`; `claude --permission-mode plan`; `/plan <task>`; `"defaultMode": "plan"` in settings; the mode menu in VS Code.
4. Yes, and use auto mode (or Yes, auto-accept edits); Yes, manually approve edits; No, keep planning.
5. Press `Esc` first (then `Shift+Tab` to change mode). `Shift+Tab` at the prompt approves the plan.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| "Interview me until you could write the spec, then write it to SPEC.md." | Spec interview |
| `/clear` after the spec | Build from a clean context |
| `Shift+Tab` → `⏸ plan mode on` | Enter plan mode |
| `claude --permission-mode plan` | Start in plan mode |
| `/plan <task>` | Plan mode for one prompt |
| `Ctrl+G` | Edit the plan in your editor |
| No, keep planning | Send feedback; revise the plan |
| `Esc` at the approval prompt | Leave without approving |
| `"defaultMode": "plan"` | Plan mode by default |
| `opusplan` | Opus for planning, Sonnet for execution |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Brainstorm with Claude first" (interview prompt, fresh session)
- [Choose a permission mode](https://code.claude.com/docs/en/permission-modes.md): "Analyze before you edit with plan mode", review and approve a plan, set plan mode as the default
- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): "Plan before editing"
- [Use the VS Code extension](https://code.claude.com/docs/en/vs-code-guide.md): plan review as a Markdown document
- [Model configuration](https://code.claude.com/docs/en/model-config.md): `opusplan`
- [Explore the context window](https://code.claude.com/docs/en/context-window.md): plans reloaded after compaction

**Video companion (Udemy):** lecture 73 (Sessions, Commands, and Modes).

---

[⬅ The feature loop](../03-the-feature-loop/README.md) · [⬆ Phase 4](../README.md) · [Test first and verify ➡](../05-test-first-and-verification/README.md)
