# 8.6 Safety for unattended runs

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~11 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- When nobody watches a run, nobody catches a wrong assumption. The docs: *"you find out the next morning that it spent the whole night building on the wrong assumption."*
- Before any unattended run, answer **five questions**: what does **done** look like; how does it **check its own work**; what may it **touch**; what **stops** it; and where does the result go and **who signs off**.
- Put each answer in a **deterministic** place where you can: tests and a `Stop` hook for "done", deny rules and the sandbox for "touch", `--max-turns` and `--max-budget-usd` for "stops", **branch protection** for "signs off". Prompts and auto mode are judgments, not guarantees.
- **Protect `main` with a branch rule the automation can't bypass.** A rule your own account can bypass doesn't stop a cloud task acting as you.
- **Watch the first few runs** before trusting any new automation. Read the transcripts, not just the status.

## What it is

In plain words: this step is a checklist and the reasons behind it. It ties together everything in Phase 8 (headless scripts, `/loop`, cloud tasks, GitHub Actions, the Agent SDK) and the safety tools from earlier phases.

The docs' tip: *"Before a run goes unattended, make sure it knows what done looks like, can check its own work, and can only touch what it should. Give it a cap on turns or spend, and have a person approve the result at the end."*

Terms:

- **Unattended run:** any run you don't watch live: a script you start and leave, a nightly task, a CI job.
- **Deterministic control:** a mechanism Claude Code or GitHub enforces whatever the model decides ([0.4](../../00-how-claude-code-works/04-deterministic-vs-model-followed-rules/README.md)).
- **Sign-off:** a person's approval before anything irreversible: merge, deploy, release.

## Why it matters

While you watch, small problems cost a message: *"no, use the other API"*. Unattended, the same problem compounds. The docs' description of what changes:

*"While you're watching, Claude missing some piece of context isn't a big deal: you notice within a message or two and tell it. In a run you started before going to bed, nobody tells it, and you find out the next morning that it spent the whole night building on the wrong assumption."*

Three real ways this goes wrong:

- A nightly task with no done condition "improves" the same file every night.
- A script with no turn cap loops on an error it can't fix until the plan limit stops it.
- A cloud task running as a repo admin pushes straight to `main`, because the branch rule allowed admins to bypass it.

Each one maps to one of the five questions.

## How it works

### The five questions

From Best practices, *"with that specific task in mind"*:

| # | Question | Model-judged answers | Deterministic answers |
| --- | --- | --- | --- |
| 1 | **Does it know what done looks like?** | A goal in the prompt, a spec file | A failing test it has to turn green |
| 2 | **Can it check its own work?** | A request for evidence, `/goal`, a review step | The test suite, a typecheck, a `Stop` hook, CI |
| 3 | **What's it allowed to touch?** | Auto mode's classifier | Permission rules, `dontAsk`, the sandbox, a worktree, the one branch it may push to |
| 4 | **What stops it?** | Claude's own judgment | `--max-turns`, `--max-budget-usd`, a spend limit, a job timeout |
| 5 | **Where does the result go, and who signs off?** | Claude's summary | A PR, then a person approving the merge, the deploy, or anything you can't take back |

For an unattended run, prefer the right-hand column. The docs warn: *"Auto mode is a classifier model that judges actions. It's good at that, but like any judgment call it can be wrong... so your 'never' rules belong in deny rules or hooks."*

### Applying them per tool

| Question | `claude -p` script ([8.1](../01-headless-mode/README.md)) | Cloud task ([8.3](../03-cloud-scheduled-tasks/README.md)) | GitHub Actions ([8.4](../04-github-actions/README.md)) |
| --- | --- | --- | --- |
| 1. Done | "Reply OK or FAIL"; `--json-schema` | Done condition written in the prompt | Clear acceptance criteria in the issue |
| 2. Check | Tests in the prompt; a `Stop` hook (not in `--bare`) | Tests in the prompt; CI on the PR | CI on the PR |
| 3. Touch | `--allowedTools`, `--permission-mode dontAsk`, a branch | Only the repos and connectors it needs; `claude/` branches | Workflow `permissions`; `--allowedTools` in `claude_args` |
| 4. Stops | `--max-turns`, `--max-budget-usd` | Plan usage, hourly run limits | `--max-turns`, `timeout-minutes`, concurrency |
| 5. Sign-off | You review `git diff` | Branch protection + you merge | Branch protection + you merge |

### Question 3 in depth: what it may touch

Layer the controls you learned earlier:

- **Deny rules** hold in every permission mode, including auto and bypass ([2.7](../../02-memory-and-configuration/07-permission-rules/README.md)):

  ```json
  {
    "permissions": {
      "deny": ["Read(./.env)", "Read(./.env.local)", "Read(./secrets/**)"]
    }
  }
  ```

  Know their edges: a `Read` rule also covers some shell commands such as `cat .env`, but not a script that opens the file.
- **The sandbox** for OS-level limits on shell commands ([2.8](../../02-memory-and-configuration/08-sandboxing/README.md)). Strict sandbox mode turns off the "retry outside the sandbox" request.
- **Hooks** for "must never" actions: a `PreToolUse` hook that exits 2 blocks in every mode ([6.3](../../06-extending-claude-code/03-hooks/README.md)).
- **Isolation:** a branch at minimum; a worktree for parallel runs ([7.3](../../07-parallel-agents/03-worktrees/README.md)); a container for agents on servers ([8.5](../05-agent-sdk/README.md)).
- `bypassPermissions` *"only makes sense in a disposable container."*

### Question 5 in depth: branch protection

Every Phase 8 tool can push or open PRs. What keeps a bad change off `main` is a GitHub branch rule or ruleset, not a sentence in a prompt.

- Require a PR with at least one approval and passing status checks.
- **Don't allow bypassing**, including for administrators. Cloud tasks push with *your* connected GitHub access, and *"a rule that access can bypass doesn't block a run's push."*
- Test the rule: try a direct push to `main` from your own account and confirm it's rejected.

### Watching the first runs

The docs' warning: *"watch the first few runs of anything new before trusting it unattended."* For each early run:

1. Read the **transcript or log**, not only the status. A cloud task's **Succeeded** means the session ended normally, not that the work was right.
2. Check the **output**: the PR, the diff, the comment.
3. Check the **cost**: `total_cost_usd` in `-p` JSON, `/usage`, or claude.ai/settings/usage.
4. Fix the **prompt or the limits**, not the output by hand. The next run should get it right on its own.

### The parts that stay with you

From Best practices: *"Once it's going, Claude will carry a long task through on its own. The parts that stay with you are starting it, deciding what 'done' means this time, and approving the merge at the end."*

## Hands-on example

Audit one automation from this phase with [examples/unattended-run-checklist.md](examples/unattended-run-checklist.md).

**1. Pick one:** the JSDoc script (8.1), the weekly dependency task (8.3) or the `@claude` workflow (8.4).

**2. Fill in the checklist.** For the weekly dependency task, it might look like:

| Question | Answer | Deterministic? |
| --- | --- | --- |
| Done | "An open PR with passing checks, or 'No safe updates this week'" | Partly: CI decides "passing" |
| Check | `pnpm test` and `pnpm tsc --noEmit` in the run, CI on the PR | Yes (CI) |
| Touch | One repo, no connectors, `claude/` branches, package files only (by prompt) | Branch: yes. "Package files only": no, a prompt rule |
| Stops | Plan usage, hourly limits | Yes |
| Sign-off | Branch rule (no bypass), I merge | Yes, after testing the rule |

**3. Find the weakest answer.** Here it's "package files only", which is just a prompt rule. A fix: a CI check on the PR that fails if files outside `package.json` and the lockfile changed. Now a person sees a red check before merging.

**4. Test branch protection:**

```bash
git fetch origin
git switch -c test-protection origin/main
git commit --allow-empty -m "test: direct push should be rejected"
git push origin test-protection:main      # should be rejected
git switch - && git branch -D test-protection
```

The push should be rejected. The test commit is empty, so even if the push goes through, it changes no files; but then your rule isn't working, so fix it before running any automation.

**5. Record the first three runs** in the checklist's table. Trust the automation unattended only after three runs you're happy with.

## Use cases

| Automation | Weakest point to check first |
| --- | --- |
| A `-p` loop over many files | Turn cap set? Did you run it on 3 files first? |
| A nightly cloud task | Can your account bypass the `main` rule? Unneeded connectors attached? |
| `@claude` in GitHub Actions | `--max-turns` and `timeout-minutes` set? `CLAUDE.md` up to date? |
| A `/loop` that can push | Rules in `loop.md`, plus branch protection |
| An Agent SDK service | Isolation, mounted files and where the API key lives |

## Common mistakes

- **"Never push to main" only in the prompt.** → A prompt is a request. **Fix:** a branch rule with no bypass, tested.
- **Branch protection that admins can bypass.** → The automation, acting as an admin, bypasses it too. **Fix:** turn bypass off for everyone.
- **No caps.** → A stuck run burns the plan limit or API budget. **Fix:** `--max-turns`, `--max-budget-usd`, timeouts.
- **Trusting a green status.** → "Succeeded" or exit 0 isn't proof of correct work. **Fix:** read transcripts and diffs for the first runs.
- **Fixing output by hand.** → The next run makes the same mistake. **Fix:** change the prompt or the limits.
- **Auto mode as the safety net.** → It's a classifier and can be wrong. **Fix:** deny rules and hooks for "never" rules; auto mode reduces prompts, it doesn't enforce policy.
- **Running unattended on an untrusted repo without `--bare`.** → Its hooks and MCP servers run without a trust prompt. **Fix:** review `.claude/` and `.mcp.json`, or use `--bare`.

## Senior-engineer tips

- **Design for "what if it's wrong?"**, not "what if it's right?". The question isn't whether Claude usually gets it right, but what the worst wrong run could do and what stops it.
- **Reversible by default.** PRs, branches and draft comments can be thrown away. Merges, deploys and messages to customers can't; those always need a person.
- **Make the check stronger than the prompt.** A CI check that fails on out-of-scope file changes beats a paragraph asking Claude not to make them.
- **Keep a run log.** Date, cost, outcome, what you changed. After a month it tells you which automations earn their cost.
- **Start narrow and widen.** One folder, one repo, weekly instead of nightly. Widen after it's proven.

## Try it yourself

- [ ] Fill in the checklist for one automation you built in this phase. *(done when: every question has an answer and you've marked which answers are deterministic)*
- [ ] Turn one model-judged answer into a deterministic one (a CI check, a hook, a deny rule or a cap). *(done when: it's merged and you've seen it work)*
- [ ] Test that `main` rejects a direct push from your own account. *(done when: the push is rejected)*
- [ ] Record the first three runs of a new automation in the checklist. *(done when: three rows filled, with what you changed after each)*

## Check your understanding

1. Name the five questions to answer before an unattended run.
2. Why isn't auto mode enough to keep an unattended run from doing something harmful?
3. Your branch rule protects `main`, but a cloud task pushed to it anyway. What's the likely cause?
4. A run reports success. What should you still do for the first few runs?
5. Which parts of an unattended workflow stay with you, according to the docs?

<details>
<summary>Answers</summary>

1. Does it know what done looks like? Can it check its own work? What's it allowed to touch? What stops it? Where does the result go, and who signs off?
2. Auto mode is a classifier: a model's judgment, which can be wrong and can be tuned or turned off. "Never" rules belong in deny rules or hooks, which are enforced.
3. The rule allowed bypassing, and the task pushes with your GitHub access, which can bypass it. Turn bypass off for everyone.
4. Read the transcript or log, check the actual output and its cost, and fix the prompt or limits rather than the output.
5. Starting it, deciding what "done" means this time, and approving the merge at the end.

</details>

## Quick reference

| Question | Strongest controls |
| --- | --- |
| 1. Done | A failing test to turn green; `/goal`; a done condition in the prompt |
| 2. Check | Test suite, typecheck, `Stop` hook, CI, `/code-review` |
| 3. Touch | Deny rules, `--allowedTools`, `dontAsk`, sandbox (strict mode), worktree or container, one branch |
| 4. Stops | `--max-turns`, `--max-budget-usd`, `timeout-minutes`, spend limits |
| 5. Sign-off | PR + branch rule with no bypass + a person who merges |
| Before trusting it | Watch and record the first three runs |

## Sources

**Official docs:**

- [Best practices](https://code.claude.com/docs/en/best-practices.md): "Let Claude run without you" (the five questions), deterministic vs non-deterministic instructions, "Give Claude a check to run", "Limit access with permission rules and the sandbox", permission modes and auto mode, "Run Claude from a script", "Start runs on a schedule or an event"
- [Automate work with scheduled tasks](https://code.claude.com/docs/en/routines.md): repositories and branch permissions
- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless.md): workspace trust in `-p` runs

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ The Agent SDK](../05-agent-sdk/README.md) · [⬆ Phase 8](../README.md) · [Phase 9: Capstone and portfolio ➡](../../09-capstone/README.md)
