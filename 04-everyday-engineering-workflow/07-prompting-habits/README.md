# 4.7 Prompting habits and the prompt library

> **Phase 4 · The everyday engineering workflow** · Step 7 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The docs' Prompt library names six patterns that make prompts work:
  1. **describe the outcome, not the steps**;
  2. **give Claude a way to check its own work**;
  3. **point at a reference**;
  4. **state a measurable target**;
  5. **give it the artifact** (errors, logs, screenshots, `@file`);
  6. **say how you want the answer.**
- Add the habits from Best practices:
  - name the file, the symptom and what "fixed" looks like;
  - say *"be ambitious"* when you want the full version;
  - always ask for evidence;
  - watch the first minute.
- **Course-correct with facts**: *"that is not right: the function signature needs to stay backward-compatible. try a different approach."* After two failed corrections, `/clear` and write a better prompt.
- Turn repeated corrections into permanent fixes: *"add a rule to CLAUDE.md so this stops happening."*
- Keep a **personal prompt library** of prompts that worked on your project. The ones you reuse most become skills in Phase 6.

## What it is

**In plain English:** prompting well isn't about magic words. It's about giving Claude what a good colleague would need: the goal, the context, how to check, and how you want the answer. This step collects the patterns and ready-made prompts from the official docs, so you can adapt them instead of starting from a blank line.

The Prompt library describes its prompts as *"starting points rather than scripts"*: replace the file names and numbers with your own.

## Why it matters

Two developers, the same task, the same model:

- **Developer A** writes *"make search faster"*. Claude optimises something, reports success, and nobody knows if p95 latency moved.
- **Developer B** writes *"optimize the search query to bring p95 latency from 2s down to under 500ms"*. Claude has a target, measures it, and reports the number.

The difference is a habit, not talent. Each pattern below fixes one of the four causes from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md): missing information or a missing check. Once the patterns are automatic, your corrections per task drop sharply.

## How it works

### The six patterns (from the Prompt library)

| Pattern | Why it works | Example from the docs |
| --- | --- | --- |
| **Describe the outcome, not the steps** | "Say what you want and let Claude find the files." ([0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md)) | `add rate limiting to the public API and make sure existing tests still pass` |
| **Give it a way to check its own work** | Ask for run, test, compare or verify *"so Claude iterates instead of stopping after one attempt"* | `write the migration, run it against the dev database, and confirm the schema matches` |
| **Point at a reference** | An existing pattern is clearer than any description | `add a settings page that follows the same layout as the profile page` |
| **State the measurable target** | For performance or coverage, *"give the metric and threshold"* | `get the bundle size under 200KB and show me what you removed` |
| **Give it the artifact** | Paste errors, logs, screenshots, plan output, or type `@` to reference a file | `why is the build failing? @build.log` |
| **Say how you want the answer** | *"Name the format, length, or audience."* An output style can make a format the default ([3.5](../../03-context-models-and-cost/05-output-styles/README.md)) | `explain how the payment retry logic works as an HTML page with a diagram, then open it in my browser` |

### Habits from Best practices and the syllabus

| Habit | In practice |
| --- | --- |
| **Name the file, the symptom, and what "fixed" looks like** | `the export times out for accounts over 10k rows; start in src/export/; done when the export test with 20k rows passes` |
| **Hand over evidence instead of describing it** | `cat error.log \| claude -p "what's going on here"`, screenshots, `@file` |
| **Ask for the full version** | `be ambitious: empty and error states, keyboard navigation` |
| **Always ask for evidence** | `show me the command and its output`, not "all tests pass" |
| **Watch the first minute** | `Esc` when Claude opens the wrong files; after two failed corrections, `/clear` and one better prompt |
| **Plan larger or riskier changes** | The Prompt library ends by recommending plan mode for those ([4.4](../04-spec-and-plan-mode/README.md)) |

### A selection from the prompt library

All prompts are verbatim from the docs; adapt the names to your project.

**Orientation**
- `give me an overview of this codebase: architecture, key directories, and how the pieces connect`
- `what would break if I deleted the retryWithBackoff helper?`
- `which files would I need to touch to add a dark mode toggle to settings?`
- `look through the commit history of internal/auth/session.go and summarize how it evolved and why`

**Planning**
- `plan how to refactor the payment module to support multiple currencies. list the files you would change, but don't edit anything yet`
- `I want to build per-workspace rate limits. interview me about implementation, UX, edge cases, and tradeoffs until we have covered everything, then write the spec to SPEC.md`
- `list the error states, empty states, and edge cases for the file upload flow that the design needs to cover`

**Building**
- `look at how the existing webhook handler is implemented to understand the pattern, then build a payments webhook handler the same way`
- `find every place we say "Sign up free" or a close variant, show me each one in context, then update them all to "Start free trial". leave tests and the changelog alone`
- `read issue #312, implement the fix, and run the tests` (needs the `gh` CLI signed in)

**Testing**
- `write tests for app/parsers/feed.py, run them, and fix any failures`
- `write tests for the password reset flow first, then implement it until they pass`
- `read coverage/coverage-summary.json and add tests for the lowest-covered files until each is above 80%`

**Debugging**
- `users are seeing 500 errors on /api/settings. investigate and tell me what is going on`
- `here is a build error. fix the root cause and verify the build succeeds` (paste the error first)
- `the login button extends 20px beyond the card border on mobile. fix it.`

**Review**
- `review my uncommitted changes and flag anything that looks risky before I commit`
- `use a subagent to review src/api/ for security issues and report what it finds`

**Course correction**
- `that is not right: the function signature needs to stay backward-compatible. try a different approach`
- `that is too much. keep only the changes to the validation logic in src/forms/ and undo your other edits`
- `you keep using default exports when this project uses named exports. add a rule to CLAUDE.md so this stops happening`

**Wrap-up and setup**
- `summarize what we did this session and suggest what to add to CLAUDE.md`
- `create a /precommit skill for this project that runs the linter and tests, then drafts a commit message`

The [full Prompt library](https://code.claude.com/docs/en/prompt-library.md) has more than 50 prompts, including design-to-code, git, incidents and data.

### Anatomy of a strong prompt

```text
users report login fails after the session times out.       ← symptom (artifact/evidence)
look at token refresh in src/auth/,                           ← where to start (reference)
write a failing test that reproduces it, then fix it.         ← check (test first)
keep the public API unchanged.                                ← constraint
show me the test run before and after.                        ← evidence / answer format
```

### Course correction: three moves

| Situation | Move | Example |
| --- | --- | --- |
| Wrong direction | State the violated constraint and ask for a different approach | `that is not right: <constraint>. try a different approach` |
| Too much changed | Narrow the scope and undo the rest | `that is too much. keep only <area> and undo your other edits` |
| Same mistake again | Make the fix permanent | `add a rule to CLAUDE.md so this stops happening` |

After **two** failed corrections, stop correcting: `/clear` (or `/rewind`) and write one better prompt that includes what you learned ([0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md)).

### Words that don't help

From Best practices and Model configuration:
- *"think hard"*, *"be thorough"*, *"think step by step"* are ordinary text. Use `/effort` or `ultrathink` ([3.3](../../03-context-models-and-cost/03-models-and-effort/README.md)).
- *"don't be lazy, keep going"* isn't needed. Say `continue`, or use `/goal` ([4.6](../06-the-goal-command/README.md)).
- IMPORTANT and ALL CAPS make Claude over-apply rules.

## Hands-on example

**1. Start your own library.** Copy [examples/my-prompts.md](examples/my-prompts.md) into your practice project's notes.

**2. Rewrite three real prompts.** Find three prompts you sent recently (press `Up` or `Ctrl+R` in Claude Code to find them). Rewrite each using at least three of the six patterns. For example:

```text
Before: make the dashboard faster
After:  the dashboard takes ~3s to load with 500 projects (see the Network panel screenshot).
        start in @src/web/pages/dashboard.tsx. get initial load under 1s with the same data,
        measure it with the existing perf script, and show me the numbers before and after.
```

**3. Run one library prompt per category** on your practice project: one orientation, one testing, one review. Adapt the names; keep the structure.

**4. Practise course correction.** In your next task, when Claude goes slightly wrong, use the matching move from the table instead of "no, try again". If the same mistake happens twice, use the "add a rule to CLAUDE.md" prompt.

**5. End the session with the wrap-up prompt.**

```text
summarize what we did this session and suggest what to add to CLAUDE.md
```

Add anything useful to `CLAUDE.md` ([2.1](../../02-memory-and-configuration/01-claude-md/README.md)) and any prompt that worked well to your library.

## Use cases

| Situation | Patterns to use |
| --- | --- |
| Performance work | Measurable target + check + evidence |
| New component in an existing UI | Point at a reference + artifact (mockup) + be ambitious |
| Mysterious production error | Artifact (logs, screenshot) + outcome ("tell me the most likely cause") |
| Large copy or API change | Outcome + constraint ("leave tests alone") + show each change in context |
| Explaining code to a teammate or PM | Say how you want the answer (format, audience) |
| Claude keeps repeating a mistake | Course correction → rule in `CLAUDE.md` |

## Common mistakes

- **Dictating steps** → slower, and Claude follows your mistakes. **Fix:** describe the outcome; point at where to start.
- **No check in the prompt** → Claude stops after one attempt. **Fix:** "run…, test…, compare…, verify…".
- **Describing an error instead of pasting it** → Claude guesses. **Fix:** paste or `@` the artifact.
- **"Faster", "better", "cleaner"** → no target. **Fix:** a metric and a threshold, or a reference to follow.
- **Correcting with frustration** ("still wrong!") → no new information. **Fix:** state the violated constraint or fact.

## Senior-engineer tips

- **Steal shamelessly, then adapt.** The prompt library is a set of proven structures. Your job is to fill in your project's specifics.
- **Your best prompts are future skills.** When you paste the same prompt for the third time, turn it into a skill (Phase 6), so the whole team gets it.
- **Constraints are where seniority shows.** "Keep the public API", "leave tests alone", "no new dependencies": knowing what must not change is your contribution.
- **Ask for the answer in a reviewable form.** "Show each change in context", "side-by-side before and after" and "HTML page with a diagram" make review faster.
- **End sessions by capturing learning.** The wrap-up prompt takes 30 seconds and improves every future session.

## Try it yourself

- [ ] Rewrite three of your recent prompts using at least three of the six patterns each. *(done when: before/after pairs are in your library)*
- [ ] Use one prompt from each of three library categories on your project. *(done when: you've added the adapted versions to your library)*
- [ ] Use the "add a rule to CLAUDE.md" correction once. *(done when: the rule is committed and the mistake doesn't repeat)*
- [ ] End five sessions with the wrap-up prompt. *(done when: at least one `CLAUDE.md` improvement came from it)*

## Check your understanding

1. Name the six patterns from the Prompt library.
2. Why should a prompt include a way for Claude to check its own work?
3. What should a performance prompt include?
4. Claude made the same mistake twice. What prompt makes the fix permanent?
5. What's wrong with "think harder and be thorough" in a prompt?

<details>
<summary>Answers</summary>

1. Describe the outcome, not the steps; give it a way to check its own work; point at a reference; state the measurable target; give it the artifact; say how you want the answer.
2. So Claude iterates instead of stopping after one attempt, and you get evidence that it worked.
3. The metric and the threshold (e.g. p95 from 2s to under 500ms), and a request to show the measurement.
4. Something like "you keep <mistake>. add a rule to CLAUDE.md so this stops happening".
5. They're ordinary text, not keywords. Use `/effort` or `ultrathink` for deeper reasoning, and a concrete check for thoroughness.

</details>

## Quick reference

| Pattern | Phrase to reach for |
| --- | --- |
| Outcome | "…and make sure existing tests still pass" |
| Check | "run…, test…, compare…, verify…" |
| Reference | "follow the same pattern as `<file>`" |
| Target | "from `<current>` to under `<threshold>`, show me the numbers" |
| Artifact | paste it, or `@file` |
| Answer format | "as a table / as an HTML page with a diagram / for a PM" |
| Full version | "be ambitious: …" |
| Correction | "that is not right: `<constraint>`. try a different approach" |
| Make it stick | "add a rule to CLAUDE.md so this stops happening" |
| Wrap-up | "summarize what we did this session and suggest what to add to CLAUDE.md" |

## Sources

**Official docs:**

- [Prompt library](https://code.claude.com/docs/en/prompt-library.md): prompts by task, "What makes these prompts work"
- [Best practices](https://code.claude.com/docs/en/best-practices.md): write a specific prompt, evidence, be ambitious, steer the session, what you can stop doing
- [Model configuration](https://code.claude.com/docs/en/model-config.md): "think hard" is ordinary text

**Video companion (Udemy):** lecture 15 (Prompt & Context Engineering).

---

[⬅ Keep Claude working toward a goal](../06-the-goal-command/README.md) · [⬆ Phase 4](../README.md) · [Large codebases and monorepos ➡](../08-large-codebases/README.md)
