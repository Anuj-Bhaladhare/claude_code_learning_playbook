# 4.5 Test first and verify

> **Phase 4 · The everyday engineering workflow** · Step 5 of 8
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~20 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Test first:** before any fix or feature, have Claude write a test that captures the behaviour, run it, and **show you it fails**. That test is the check Claude works against.
- **Implement against the check:** *"Make it pass; run the suite and typecheck; show me the output."* Ask for **evidence**, the command and its output, not "all tests pass".
- **Verify the real app:** tests miss UI and integration problems.
  - `/verify` builds and runs your app to confirm a change does what it should, *"without falling back to tests or type checks."*
  - `/run` launches and drives your app.
  - `/run-skill-generator` records how to build and launch your project, so both work reliably.
- For refactors, the check is **the same tests passing before and after**.
- A failing test committed before the fix is the strongest evidence a bug was real and is now fixed.

## What it is

**In plain English:** test first means you define "done" as a test *before* the code exists. Then Claude has an objective target it can check by itself, and you have proof the work is right. Verifying the real app is the final look: does the feature actually work when you use it?

These are steps 4–6 of the [feature loop](../03-the-feature-loop/README.md):

```mermaid
flowchart LR
    T["4. Test first<br/>write test → see it FAIL"] --> I["5. Implement<br/>until it PASSES<br/>+ suite + typecheck"] --> V["6. Verify<br/>the real app<br/>(/verify)"]
    V -.->|problem found| T
```

They make the "verify results" phase of the agentic loop ([0.2](../../00-how-claude-code-works/02-the-agentic-loop/README.md)) real.

## Why it matters

The Best practices page puts it plainly:

> "Claude stops when the work looks done. If it has nothing to run that tells it whether the work actually *is* done, 'looks done' is all it has to go on. In practice that makes you the test suite."

A test written *after* the code tends to test what the code does, not what it should do, so it passes by construction. A test you've **seen fail** proves two things: the behaviour was missing (or the bug was real), and the test can detect it. When it then passes, you have real evidence.

And tests still aren't the whole truth. A form can pass every unit test and still have a button hidden off-screen on mobile. That's why the last step looks at the running app.

## How it works

### Step 4: write a failing test first

The Best practices page's example of a specific prompt already includes it:

```text
users report login fails after the session times out. look at token refresh in src/auth/,
write a failing test that reproduces it, then fix it
```

To make the "fail first" step visible to you, split it:

```text
Write a failing test that reproduces this, run it, and show me it fails. Don't fix anything yet.
```

For a new feature, from the Prompt library:

```text
write tests for the password reset flow first, then implement it until they pass
```

**What a good failing test looks like:**

| Good | Not good |
| --- | --- |
| Fails for the **right reason** (the assertion about the behaviour) | Fails because of a typo, import error or missing fixture |
| Tests **behaviour** from the spec ("expired token → 401") | Tests implementation details ("calls `refresh()` twice") |
| Matches the project's existing test style | Introduces a new test framework |
| Covers the edge cases listed in `SPEC.md` | Covers only the happy path |

Check the failure output yourself. If it fails for the wrong reason, fix the test before going further.

**For bugs, commit the failing test first.** A separate commit with the failing test, followed by the fix, makes the history prove the bug existed and the fix resolved it.

### Step 5: implement against the check

```text
Make the test pass without changing it. Then run the full test suite, the typecheck and lint,
and show me the commands and their output.
```

- **"Without changing it"** stops Claude from editing the test to fit the code.
- **The full suite** catches what the fix broke elsewhere.
- **Commands and output** are the evidence: *"'All tests pass' on its own tells you very little."*

For longer implementation runs, use a goal ([4.6](../06-the-goal-command/README.md)):

```text
/goal the new password reset tests pass, the full test suite passes, and the typecheck is clean
```

### Refactors: the same tests before and after

A refactor should change structure, not behaviour. The check is that **the same tests pass before and after**:

```text
Run the test suite now and save the result. Then refactor the notification module into
smaller functions without changing behaviour. Don't modify any test files. Run the suite
again and show me both results side by side.
```

If coverage is thin, add characterisation tests first (tests that pin down what the code currently does), commit them, then refactor. From Common workflows: *"Do refactoring in small, testable increments."*

### Step 6: verify the real app

Tests and typechecks miss things a user would see immediately. Claude Code has three bundled skills for this (from the Skills docs):

| Skill | What it does |
| --- | --- |
| `/run` | "Launch and drive your app to see a change working" |
| `/verify` | "Build and run your app to confirm a code change does what it should, without falling back to tests or type checks" |
| `/run-skill-generator` | "Teach `/run` and `/verify` how to build and launch your project" |

**How they know how to run your app.** `/run` and `/verify` *"work without setup"*: they infer the launch from your project type (CLI, server, TUI, browser-driven) and from your README, `package.json` or `Makefile`. The docs warn that inference *"gets unreliable for projects that need anything beyond a standard launch: a database, an env file, a graphical session, a multi-step build."*

For those projects, run **`/run-skill-generator` once**. It:
- gets your app running from a clean environment;
- records what worked (install commands, env vars, launch script);
- commits it as a project skill at `.claude/skills/run-<name>/`.

After that, `/run`, `/verify` *"and any other agent in the repo follow the recorded recipe."* Run it again if your build or launch process changes.

`/verify` can also record its own recipe to `.claude/skills/verify/SKILL.md`. On v2.1.286 and later, when a project has its own skill named `verify` (or `simplify`), Claude's commit instructions tell it to run that skill **before each commit** (except for docs or test changes).

**Other ways to look at the result:** run the app yourself; ask for a screenshot; or use the desktop app's preview pane ([1.2](../../01-install-interfaces-sessions/02-vs-code-and-desktop/README.md)).

## Hands-on example

**Part A: fix a real bug test-first** (the syllabus exercise). Use a real bug in your practice project, or create one: change a validation so an empty email is accepted.

**1. Reproduce with a failing test.**

```text
Signups with an empty email are accepted, but they should return 400. Write a failing test
in the existing signup tests that reproduces this, run it, and show me the failure.
Don't fix anything yet.
```

**What you should see:** a new test and a failing test run, failing on the assertion about the 400 status.

**2. Commit the failing test.**

```bash
git add -A && git commit -m "test: empty email signup should return 400 (failing)"
```

**3. Fix against the check.**

```text
Make that test pass without changing it. Then run the full test suite and the typecheck,
and show me the commands and output.
```

**4. Commit the fix.** `git log --oneline -2` now shows the failing test, then the fix.

**Part B: verify the real app.**

**5. Teach Claude to run your app** (once per project):

```text
/run-skill-generator
```

**What you should see:** Claude works out how to install and launch your project, and writes a skill under `.claude/skills/run-<name>/`. Review and commit it.

**6. Verify the fix in the running app.**

```text
/verify
```

**What you should see:** Claude builds and runs the app and checks that an empty-email signup is rejected the way a user would see it.

**Part C: a refactor with the same tests before and after** (the syllabus exercise). Pick a module with good tests that touches 5+ files, and use the refactor prompt from "How it works". Confirm the same tests pass before and after, and that no test file changed (`git diff --stat -- '*test*'`).

## Use cases

| Situation | Approach |
| --- | --- |
| Bug report | Failing test that reproduces it → commit → fix → full suite |
| New feature from `SPEC.md` | Tests for each "done when" item first → implement until they pass |
| Refactor | Same suite before and after; no test file changes |
| Legacy code without tests | Characterisation tests first, commit, then change |
| UI change | Tests where possible + `/verify` or a screenshot |
| App that needs a DB and env file to start | `/run-skill-generator` once, then `/verify` per change |

## Common mistakes

- **Skipping the "see it fail" step** → the test may never have been able to fail. **Fix:** always see the failure, and check it fails for the right reason.
- **Letting Claude edit the test to make it pass** → the check no longer checks anything. **Fix:** say "without changing it"; review test diffs.
- **Running only the new test** → the fix breaks something elsewhere. **Fix:** full suite + typecheck before "done".
- **Accepting "all tests pass"** → no evidence. **Fix:** ask for commands and output.
- **Stopping at green tests for UI work** → the user-visible bug ships. **Fix:** `/verify`, a screenshot, or try it yourself.

## Senior-engineer tips

- **The failing test is your spec in executable form.** If you can't write it, the behaviour isn't defined yet. Go back to the spec ([4.4](../04-spec-and-plan-mode/README.md)).
- **Review the tests more carefully than the code.** If the tests are right and they pass, the code is probably fine. If the tests are wrong, nothing else matters.
- **Commit the recorded run recipe.** `.claude/skills/run-<name>/` turns "how do I start this app?" into shared, reusable knowledge for Claude *and* new teammates.
- **Make verification cheap.** Fast tests, a one-command start and a seeded dev database make the verify phase quick, so Claude can do it every time.
- **Keep evidence in the PR.** Paste the key command output, or link the run. Reviewers trust evidence, not claims.

## Try it yourself

- [ ] Fix one real bug test-first: the failing test is committed before the fix (syllabus exercise). *(done when: `git log` shows the failing-test commit, then the fix)*
- [ ] Do one refactor across 5+ files with no behaviour change, proven by the same tests passing before and after (syllabus exercise). *(done when: both runs shown and no test file changed)*
- [ ] Run `/run-skill-generator` on your practice project and commit the result. *(done when: `/verify` uses the recorded recipe)*
- [ ] Use `/verify` on one UI change. *(done when: you've seen it check the change in the running app)*

## Check your understanding

1. Why must you see a new test fail before implementing?
2. What three things should an "implement" prompt ask for?
3. What's the check for a refactor?
4. What does `/verify` do that the test suite doesn't?
5. When should you run `/run-skill-generator`, and where does it save its recipe?

<details>
<summary>Answers</summary>

1. It proves the behaviour is missing (or the bug is real) and that the test can detect it. A test that never failed might pass for the wrong reason.
2. Make the test pass without changing it; run the full suite and the typecheck (and lint); show the commands and output.
3. The same tests pass before and after, with no test files changed.
4. It builds and runs the app to confirm the change does what it should in the real app, "without falling back to tests or type checks". That catches UI and integration problems tests miss.
5. Once per project, especially when the app needs more than a standard launch (a database, an env file, a multi-step build), and again when the build or launch changes. It saves the recipe as a project skill at `.claude/skills/run-<name>/`.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| "Write a failing test that reproduces this, run it, show me it fails." | Test first |
| "Make it pass without changing the test; run the suite and typecheck; show me the output." | Implement against the check |
| "Don't modify any test files" + before/after runs | Refactor check |
| `/run` | Launch and drive your app |
| `/verify` | Confirm a change in the running app |
| `/run-skill-generator` | Record how to build and launch the project (`.claude/skills/run-<name>/`) |
| `.claude/skills/verify/SKILL.md` | A recorded verify recipe (runs before commits on v2.1.286+) |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Give Claude a check to run", evidence, `/verify`
- [Extend Claude with skills](https://code.claude.com/docs/en/skills.md): "Run and verify your app" (`/run`, `/verify`, `/run-skill-generator`), "Run your checks before each commit"
- [Prompt library](https://code.claude.com/docs/en/prompt-library.md): "Drive implementation from tests"
- [Common workflows](https://code.claude.com/docs/en/common-workflows.md): work with tests, refactor in small testable increments

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Specs and plan mode](../04-spec-and-plan-mode/README.md) · [⬆ Phase 4](../README.md) · [Keep Claude working toward a goal ➡](../06-the-goal-command/README.md)
