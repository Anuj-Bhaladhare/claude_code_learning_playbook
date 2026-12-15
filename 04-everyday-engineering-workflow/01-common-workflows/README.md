# 4.1 Common workflows

> **Phase 4 · The everyday engineering workflow** · Step 1 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The official "Common workflows" page is a set of **prompt recipes** for everyday jobs:
  - understanding a codebase and finding code;
  - fixing bugs and refactoring;
  - tests, pull requests and documentation;
  - working with images and `@` references.
- Each recipe follows one pattern: **start broad, narrow down, act, verify.** Ask questions first, make the change second, run a check last.
- Hand over **evidence** rather than descriptions: the command that reproduces a bug, a screenshot, an `@file` reference, piped output.
- Use `@path` to point at files (contents included if small enough) and folders (listings only). `@` references also bring in the `CLAUDE.md` files of that folder and its parents.
- These recipes are the building blocks. Steps 4.3–4.5 combine them into a disciplined **feature loop**.

## What it is

**In plain English:** this step is a cookbook. You already know how Claude Code works and how to configure it. Now you need good, reusable ways to ask for the things you do every day. The docs' recipes *"work in any Claude Code surface"*: terminal, VS Code or desktop.

The recipes share a shape, which is the agentic loop from [0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md) driven by you:

```mermaid
flowchart LR
    B["Broad question<br/>(gather context)"] --> N["Narrow question<br/>(specific area)"] --> A["Ask for the change<br/>(take action)"] --> V["Run a check<br/>(verify)"]
    V -.->|not right| N
```

## Why it matters

A beginner jumps straight to the change: *"refactor utils.js"*. Claude has to guess what you mean by refactor, which patterns you prefer and how to prove nothing broke. A senior engineer takes the same small steps every time: understand, propose, change, verify. Each step costs one short prompt and saves a round of corrections.

The recipes also teach you the *vocabulary* that works well: "while maintaining the same behavior", "in small, testable increments", "run the new tests and fix any failures". These phrases put a check into your request, which is cause 2 from [0.5](../../00-how-claude-code-works/05-why-sessions-go-wrong/README.md).

## How it works

All prompts below are quoted from the docs.

### Understand a new codebase

```text
give me an overview of this codebase
explain the main architecture patterns used here
what are the key data models?
how is authentication handled?
```

Tips from the docs:
- *"Start with broad questions, then narrow down to specific areas."*
- *"Ask about coding conventions and patterns used in the project."*
- *"Request a glossary of project-specific terms."*

### Find relevant code

```text
find the files that handle user authentication
how do these authentication files work together?
trace the login process from front-end to database
```

Tips:
- *"Be specific about what you're looking for."*
- *"Use domain language from the project."*
- Install a code intelligence plugin for *"go to definition"* and *"find references"* navigation (Phase 6).

### Fix bugs

```text
I'm seeing an error when I run npm test
suggest a few ways to fix the @ts-ignore in user.ts
update user.ts to add the null check you suggested
```

Tips:
- *"Tell Claude the command to reproduce the issue and get a stack trace."*
- *"Mention any steps to reproduce the error."*
- *"Let Claude know if the error is intermittent or consistent."*

Notice the order: **show the failure → ask for options → choose one.** You stay in control of the decision.

### Refactor

```text
find deprecated API usage in our codebase
suggest how to refactor utils.js to use modern JavaScript features
refactor utils.js to use ES2024 features while maintaining the same behavior
run tests for the refactored code
```

Tips:
- *"Ask Claude to explain the benefits of the modern approach."*
- *"Request that changes maintain backward compatibility when needed."*
- *"Do refactoring in small, testable increments."*

### Work with tests

```text
find functions in NotificationsService.swift that are not covered by tests
add tests for the notification service
add test cases for edge conditions in the notification service
run the new tests and fix any failures
```

Claude *"examines your existing test files to match the style, frameworks, and assertion patterns already in use."* Ask it for edge cases: it can suggest tests for *"error conditions, boundary values, and unexpected inputs."* Step [4.5](../05-test-first-and-verification/README.md) turns this into test-first development.

### Create pull requests

```text
summarize the changes I've made to the authentication module
create a pr
enhance the PR description with more context about the security improvements
```

Or directly: `create a pr for my changes`. Tip: *"Review Claude's generated PR before submitting and ask Claude to highlight potential risks or considerations."*

Claude links a session to a PR when it creates one with `gh pr create`. Later, `claude --from-pr 1234` finds the sessions that worked on PR 1234. Phase 5 covers `/ship` and code review.

### Documentation

```text
find functions without proper JSDoc comments in the auth module
add JSDoc comments to the undocumented functions in auth.js
improve the generated documentation with more context and examples
check if the documentation follows our project standards
```

Tips:
- *"Specify the documentation style you want (JSDoc, docstrings, etc.)."*
- *"Ask for examples in the documentation."*

### Images

Add an image by:
- dragging it into the window;
- pasting it with `Ctrl+V` (`Alt+V` on Windows and WSL);
- giving its path: `Analyze this image: /path/to/your/image.png`.

```text
Here's a screenshot of the error. What's causing it?
Generate CSS to match this design mockup
This is our current database schema. How should we modify it for the new feature?
```

Tip: *"Use images when text descriptions would be unclear or cumbersome."*

### Reference files and folders with `@`

```text
Explain the logic in @src/utils/auth.js
What's the structure of @src/components?
```

| Detail (from the docs) | Meaning |
| --- | --- |
| A file's content is included when it fits the Read tool's limit (25,000 tokens by default); text files over 256KB aren't included | Small files go straight into context |
| *"Directory references show file listings, not contents"* | Folders give Claude a map, not every file |
| *"@ file references add `CLAUDE.md` in the file's directory and parent directories to context"* | Folder-specific instructions come along |
| You can reference several files in one message | `@file1.js and @file2.js` |
| `PreToolUse` hooks don't run for `@` references | To block a path, use a `Read` deny rule ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)) |

### Other recipes on the page

| Recipe | Example | Covered in |
| --- | --- | --- |
| Delegate research | `use a subagent to investigate how our auth system handles token refresh` | Phase 7 |
| Pipe into scripts | `git log --oneline -20 \| claude -p "summarize these recent commits"` | Phase 8 |
| Parallel sessions | `claude --worktree feature-auth` | Phase 7 |
| Plan before editing | `claude --permission-mode plan` | [4.4](../04-spec-and-plan-mode/README.md) |
| Ask about Claude Code | `what are the limitations of Claude Code?` | [0.6](../../00-how-claude-code-works/06-delegate-dont-dictate/README.md) |
| Run on a schedule | Be explicit about *"what success looks like and what to do with results"* | Phase 8 |

## Hands-on example

Run the recipes on your practice project. Start each section with `/clear` ([3.1](../../03-context-models-and-cost/01-the-context-window/README.md)).

**1. Understand** (the syllabus exercise):

```text
give me an overview of this codebase
```

```text
trace the signup process from front-end to database
```

Check the trace against what you know. Note anything Claude got wrong: it may be a fact to add to `CLAUDE.md` ([2.1](../../02-memory-and-configuration/01-claude-md/README.md)).

**2. Find a coverage gap:**

```text
find functions in the API layer that are not covered by tests
```

**3. Fill it, with a check:**

```text
add tests for the most important uncovered function, including edge conditions,
then run the new tests and fix any failures
```

**What you should see:** tests in your project's existing style, a test run, and fixes if needed. Ask for the command and output if Claude doesn't show them.

**4. Use an image.** Take a screenshot of one page of your app and paste it:

```text
[Image #1] is our settings page. List three accessibility problems you can see.
```

**5. Prepare a PR description** (don't create the PR yet):

```text
summarize the changes I've made on this branch as a PR description, and highlight
potential risks a reviewer should check
```

## Use cases

| Situation | Recipe to start from |
| --- | --- |
| First day on a new repo | Understand → find relevant code → glossary of terms |
| A stack trace from production | Fix bugs: reproduce command + options + choose |
| Upgrading an old module | Refactor: find deprecated usage → suggest → refactor "while maintaining the same behavior" → run tests |
| Low test coverage before a change | Work with tests: find uncovered → add → edge cases → run |
| UI bug report with a screenshot | Images + fix bugs |
| Writing the PR | Summarise changes → create PR → ask for risks |

## Common mistakes

- **Skipping the understanding step** → Claude changes code it hasn't understood. **Fix:** one or two questions first, even on familiar code.
- **"Fix it" without a reproduction** → Claude guesses at the cause. **Fix:** give the exact command and the error output, or pipe it in.
- **Refactoring without saying "same behavior"** → behaviour quietly changes. **Fix:** say it, and end with "run the tests".
- **`@`-mentioning whole folders to "give context"** → you get listings, not contents, and your context fills with paths. **Fix:** mention specific files; let Claude explore the rest.
- **Creating PRs without reviewing them** → Claude's summary becomes the record of what changed. **Fix:** read the diff and ask for risks before submitting.

## Senior-engineer tips

- **Ask for options before decisions.** "Suggest a few ways to fix…" keeps you as the decision-maker on anything non-trivial.
- **Every action prompt ends with a check.** "…and run the tests", "…and show me the output". It's the cheapest quality improvement there is.
- **Turn good recipes into skills.** When you use the same multi-step recipe for the third time, it's a candidate for a skill (Phase 6).
- **Use domain language.** Ask about "invoices" and "billing periods", not "the stuff in /src/b". Claude searches better with the words your code uses.
- **Feed discoveries back.** When a recipe reveals a convention or a trap, add one line to `CLAUDE.md` so the next session starts knowing it.

## Try it yourself

- [ ] Ask Claude for an overview of your project, then trace one feature from frontend to database. *(done when: you've checked the trace and recorded any errors)*
- [ ] Add tests for one uncovered function using the "work with tests" recipe. *(done when: new tests pass and you've seen the output)*
- [ ] Do one small refactor with "while maintaining the same behavior" and a test run. *(done when: the same tests pass before and after)*
- [ ] Write your own version of one recipe for your project (e.g. "trace a request through our API") and save it in `NOTES.md`. *(done when: you've reused it once)*

## Check your understanding

1. What four-step shape do the docs' recipes share?
2. What should you give Claude when asking it to fix a bug?
3. What's the difference between `@src/auth.ts` and `@src/components`?
4. Which phrase in the refactor recipe protects behaviour, and which step proves it?
5. What does the docs' PR tip recommend before you submit?

<details>
<summary>Answers</summary>

1. Start broad, narrow down, act, verify.
2. The command to reproduce it and the stack trace, plus steps to reproduce and whether it's intermittent or consistent.
3. A file reference includes the file's content (if it fits the size limit); a directory reference shows a file listing, not contents.
4. "while maintaining the same behavior"; "run tests for the refactored code" proves it.
5. Review the generated PR and ask Claude to highlight potential risks or considerations.

</details>

## Quick reference

| Job | Starter prompt |
| --- | --- |
| Overview | `give me an overview of this codebase` |
| Find code | `find the files that handle <feature>` |
| Trace | `trace the <flow> from front-end to database` |
| Bug | `I'm seeing an error when I run <cmd>` → `suggest a few ways to fix…` |
| Refactor | `refactor <file> … while maintaining the same behavior` → `run tests` |
| Tests | `find functions … not covered by tests` → `add tests…` → `run the new tests and fix any failures` |
| PR | `summarize the changes…` → `create a pr` |
| Image | Paste with `Ctrl+V` / `Alt+V`, or give its path |
| Reference | `@path/to/file`, `@folder/` |

## Sources

**Official docs:**

- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): prompt recipes for codebases, bugs, refactoring, tests, PRs, docs, images, `@` references, plus pointers to plan mode, subagents, worktrees and scripts

**Video companion (Udemy):** lecture 81 (Building a Local React & TypeScript Kanban Board with Claude Code).

---

[⬅ Phase 4 overview](../README.md) · [⬆ Phase 4](../README.md) · [Best practices, second read ➡](../02-best-practices-deep-dive/README.md)
