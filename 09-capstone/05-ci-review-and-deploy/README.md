# 9.5 CI, review and deploy

> **Phase 9 · Capstone and portfolio** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~13 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **CI on GitHub** runs **lint, typecheck and tests** on every PR, plus a **Claude review** posted on the PR. Set CI up early (PR 2 in 9.4) so every feature PR is checked.
- For the Claude review, use the docs' **review workflow** with the `code-review` plugin and `--comment` ([8.4](../../08-automation/04-github-actions/README.md)). Install the Claude GitHub App with `/install-github-app`.
- Run a **security scan** before you deploy and **fix every high-severity finding with a regression test** ([5.4](../../05-review-prs-and-security/04-security-scanning/README.md)).
- **Deploy to a free tier** (Vercel, Render, Fly.io or similar) and write a **rollback plan** before the first deploy. Practise one rollback.
- Set up **one scheduled task** that runs on the project, such as weekly dependency updates ([8.3](../../08-automation/03-cloud-scheduled-tasks/README.md)), and protect `main` with a rule nothing can bypass.

## What it is

In plain words: this step makes the capstone behave like a production project. Every change is checked automatically and reviewed by a second agent, security problems are found and fixed before launch, the app is live at a public URL, you know how to undo a bad release, and one maintenance job runs on its own.

| Piece | Required by the syllabus | Learned in |
| --- | --- | --- |
| CI: lint, typecheck, tests | Yes | Phase 4 checks; this step |
| Claude review on every PR | Yes | [8.4](../../08-automation/04-github-actions/README.md), [5.1](../../05-review-prs-and-security/01-local-code-review/README.md) |
| Security scan, high findings fixed | Yes | [5.4](../../05-review-prs-and-security/04-security-scanning/README.md) |
| Free-tier deploy with a rollback plan | Yes | This step |
| One scheduled task | Yes | [8.2](../../08-automation/02-loop-and-local-scheduling/README.md), [8.3](../../08-automation/03-cloud-scheduled-tasks/README.md) |

## Why it matters

Local checks depend on someone running them. CI doesn't. With CI and branch protection, a PR that breaks the typecheck simply can't merge, whether it was written by you, Claude in a session, `@claude` in an issue or a scheduled task.

The deploy and rollback plan answer the question every reviewer of your portfolio asks silently: *does this person ship, and do they think about what happens when shipping goes wrong?* A live URL plus a written, practised rollback is strong evidence. A "works on my machine" project isn't.

## How it works

```mermaid
flowchart LR
    PR[Pull request] --> CI[CI: lint, typecheck, tests]
    PR --> CR[Claude review<br/>comments on the PR]
    CI & CR --> Y[You review and merge<br/>branch rule: checks + approval]
    Y --> D[Deploy from main<br/>free-tier host]
    D -.bad release.-> RB[Rollback plan]
    ST[Scheduled task<br/>weekly deps PR] --> PR
```

### 1. CI: lint, typecheck, tests

Have Claude write the workflow, then review it like any other code:

```text
Write .github/workflows/ci.yml that runs on pull requests and pushes to main.
It should install dependencies with pnpm, then run pnpm lint, pnpm typecheck and
pnpm test as separate steps. Add a job timeout. Use the current major versions of
the official GitHub actions. Explain each step briefly.
```

What to check in the result: it runs on `pull_request`, the commands match your `CLAUDE.md`, there's a timeout, and it doesn't use secrets it doesn't need. Add your end-to-end test as a separate job once it's stable.

Then require it: in the `main` branch rule, mark the CI checks as **required** and turn bypass off.

### 2. Claude review on every PR

1. Install the app and secret with `/install-github-app` ([8.4](../../08-automation/04-github-actions/README.md)), choosing the review workflow, or add it by hand.
2. Use the docs' review workflow: [examples/claude-review.yml](examples/claude-review.yml). It installs the `code-review` plugin and runs `/code-review:code-review --comment` on the PR, so findings appear as inline comments (or one summary comment when there are none). It skips drafts.
3. The example adds `timeout-minutes: 20` and uses a subscription token (`CLAUDE_CODE_OAUTH_TOKEN`). For an API key, swap the credential line as its comment shows.

You still decide on every finding, as in [5.1](../../05-review-prs-and-security/01-local-code-review/README.md). Add your review priorities to `REVIEW.md` ([5.6](../../05-review-prs-and-security/06-managed-code-review/README.md)).

### 3. Security scan

Before the first deploy:

| When | Tool | From |
| --- | --- | --- |
| While Claude writes code | `/plugin install security-guidance@claude-plugins-official` | 5.4 |
| On a branch, on demand | `/security-review` | 5.4 |
| Whole codebase, before launch | `/plugin install claude-security@claude-plugins-official`, then `/claude-security` | 5.4 |

For every high-severity finding: write a failing test that shows the problem, fix it, and ship it as its own PR through the loop (9.4). Common capstone findings to check yourself as well: missing team-membership checks on API routes, secrets in client code, and unvalidated input.

### 4. Deploy to a free tier, with a rollback plan

The Claude Code docs don't cover hosting, so follow your host's own documentation for the deploy itself. What this step requires is the discipline around it:

- **Secrets** live in the host's environment settings, never in the repository.
- **Migrations** are additive first (add, backfill, remove later), so the previous app version still works with the new schema.
- **Deploys come from `main`** after CI is green.
- **A written rollback plan** before the first deploy: [examples/rollback-plan.md](examples/rollback-plan.md), saved as `docs/deploy.md`.
- **One rollback drill:** deploy a harmless change, roll it back using your plan, and time it.

Claude can help draft the host configuration and the plan. Ask it to read the host's docs pages you link, rather than relying on what it remembers, because hosting platforms change often.

### 5. One scheduled task

Pick one from Phase 8:

| Option | Example | Runs |
| --- | --- | --- |
| Cloud scheduled task ([8.3](../../08-automation/03-cloud-scheduled-tasks/README.md)) | Weekly dependency-update PR ([prompt](../../08-automation/03-cloud-scheduled-tasks/examples/weekly-deps-prompt.md)) | With your laptop closed |
| GitHub Actions with `on: schedule` ([8.4](../../08-automation/04-github-actions/README.md)) | A daily summary of commits and open issues | In your CI |
| Desktop scheduled task ([8.2](../../08-automation/02-loop-and-local-scheduling/README.md)) | A morning check of the deployed app | On your machine |

Before it runs unattended, fill in the checklist from [8.6](../../08-automation/06-unattended-run-safety/README.md) and watch its first runs.

## Hands-on example

**1. CI PR.** Branch `chore/ci`, ask Claude for the CI workflow (prompt above), review it, ship it with `/ship`, and confirm the checks run on the PR itself.

**2. Review PR.** Add [examples/claude-review.yml](examples/claude-review.yml) as `.github/workflows/claude-review.yml` (after `/install-github-app` has created the secret). On the next PR, confirm Claude's comments appear.

**3. Protect `main`.** Require the CI checks and one approval; turn bypass off; test it with the safe push test from [8.6](../../08-automation/06-unattended-run-safety/README.md).

**4. Security scan.** Run `/claude-security` on the codebase (or `/security-review` on a branch with your latest changes). For each high finding:

```text
Write a failing test in tests/security/ that reproduces this finding: <finding>.
Run it and show me it fails. Don't fix it yet.
```

Then fix it, ship it, and log it in your PR log as a notable moment.

**5. Deploy.** Follow your host's docs to connect the repository, set environment variables and run migrations. Write `docs/deploy.md` from the rollback template before the first production deploy.

**6. Rollback drill.** Change the footer text, deploy, then roll back using only your written plan. Record the time it took in the plan's table.

**7. Scheduled task.** Create the weekly dependency task (8.3), click **Run now**, read the transcript, and record its first runs.

## Use cases

| Situation | What to do |
| --- | --- |
| A PR fails CI | Ask Claude in that session to read the failing job's output and fix it; or let `/ship`'s watch handle it |
| Claude review reports a finding you disagree with | Reply on the PR with your reason; log it |
| A security finding is real | Test first, fix, its own PR |
| A deploy breaks the core loop | Follow `docs/deploy.md`: roll back first, then fix forward through the loop |
| The scheduled task opens a PR with a failing check | Read its transcript, improve the prompt; don't merge |

## Common mistakes

- **Adding CI at the end.** → Ten PRs were merged without checks. **Fix:** CI is PR 2.
- **CI that isn't required.** → A red PR can still be merged. **Fix:** required checks in the branch rule, no bypass.
- **Treating Claude review as approval.** → It's a reviewer, not the decider. **Fix:** you decide on each finding and approve the merge.
- **Fixing security findings without a test.** → The same bug can return silently. **Fix:** a regression test first, every time.
- **Secrets in the repository or client code.** → Leaked keys. **Fix:** host environment settings; deny rules for `.env` (9.3).
- **No rollback plan until something breaks.** → Panic at the worst time. **Fix:** write it before the first deploy, and practise once.
- **Destructive migrations on deploy.** → The previous version can't run, so rollback fails. **Fix:** additive-first migrations.

## Senior-engineer tips

- **Make every check a gate.** A check that doesn't block merging is a suggestion. Required checks plus no bypass turn CI and review into guarantees.
- **Two reviewers, different strengths.** CI's Claude review sees the PR diff fresh; your `spec-reviewer` checks it against `SPEC.md`; you check judgment. Use all three on risky PRs.
- **Rollback is a feature.** Practise it like one. A timed drill in `docs/deploy.md` is rare and impressive in a portfolio.
- **Ask Claude to read the host's current docs.** Platforms change; Claude's memory of them may be old. Paste the doc link and ask it to follow that page.

## Try it yourself

- [ ] Add CI (lint, typecheck, tests) and the Claude review workflow, both running on every PR. *(done when: a test PR shows both, and `main` requires them)*
- [ ] Run a security scan and fix every high-severity finding with a regression test. *(done when: each fix is merged with its test, the fifth part of the syllabus checklist)*
- [ ] Deploy to a free tier with `docs/deploy.md` written first, and do one rollback drill. *(done when: the app is live and the drill's time is recorded)*
- [ ] Set up one scheduled task and watch its first runs. *(done when: at least one run is reviewed in your notes)*

## Check your understanding

1. Why should CI be set up early rather than at the end?
2. What does `--comment` do in the review workflow's prompt?
3. What's the required follow-up for each high-severity security finding?
4. Why do additive-first migrations matter for rollback?
5. What makes a CI check a guarantee rather than a suggestion?

<details>
<summary>Answers</summary>

1. So every feature PR is checked automatically from the start, and the PR history shows green checks throughout.
2. It makes Claude post its review on the pull request (inline comments, or one summary comment if it finds nothing). Without it, findings only appear in the workflow log.
3. A failing test that reproduces it, the fix, and its own PR through the feature loop.
4. The previous app version still works with the new schema, so you can redeploy it without undoing the migration.
5. It's a required status check in a branch rule that nobody (including admins and automation) can bypass.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `.github/workflows/ci.yml` | Lint, typecheck, tests on every PR |
| [examples/claude-review.yml](examples/claude-review.yml) | Claude review comments on every PR |
| `/install-github-app` | App and secret for Claude in GitHub |
| `/security-review`, `/claude-security` | Security scans |
| Branch rule: required checks, approval, no bypass | Make checks gates |
| [examples/rollback-plan.md](examples/rollback-plan.md) → `docs/deploy.md` | Deploy and rollback plan |
| `/schedule` or claude.ai/code/routines | The scheduled task |

## Sources

**Official docs:**

- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md): `/install-github-app`, the code review workflow with the `code-review` plugin and `--comment`, credentials, cost guards
- [Automate work with scheduled tasks](https://code.claude.com/docs/en/routines.md): the scheduled task and branch protection
- Earlier lessons: security scanning (5.4), unattended-run safety (8.6)

**Primary syllabus:** the capstone requirements for CI with Claude review, a security scan, a free-tier deploy with a rollback plan, and one scheduled task. Hosting providers aren't covered by the Claude Code docs; follow each host's own documentation.

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Building with the feature loop](../04-building-with-the-loop/README.md) · [⬆ Phase 9](../README.md) · [Portfolio write-up ➡](../06-portfolio-writeup/README.md)
