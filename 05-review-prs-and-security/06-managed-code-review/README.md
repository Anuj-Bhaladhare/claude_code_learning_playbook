# 5.6 Managed Code Review

> **Phase 5 · Code review, pull requests and security** · Step 6 of 6
> **Status:** ✅ Written · **Level:** 🟡 Intermediate · **Reading time:** ~10 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Code Review** is a **managed service** that reviews pull requests on **GitHub** for an organization. An **Owner** of a Claude organization on a **Team or Enterprise** plan turns it on. It runs on Anthropic's infrastructure, not in your session.
- Each review goes through four stages: **find** (several agents in parallel) → **verify** (filter out false positives) → **rank** (by severity) → **post** (inline comments, a summary, and a check run named **Claude Code Review**).
- Its default focus is **correctness: bugs that would break production**. It doesn't approve or block PRs on its own, and it doesn't build or run your code.
- Review levels: **Quick**, **Standard** (default) and **Deep**. Anyone with write access can trigger a review by commenting `@claude review`.
- Tune it with `REVIEW.md` and `CLAUDE.md` in your repository. You don't need to set it up as an individual. Just know it exists, and how it relates to `/code-review`.

## What it is

**In plain English:** `/code-review` ([5.1](../01-local-code-review/README.md)) is a review *you* run on *your* machine. Managed Code Review is the same idea run *for the whole organization*: every PR in chosen repositories can get an automatic, verified review posted directly on GitHub, without anyone typing a command.

From the official docs, each review runs these stages:

| Stage | What happens |
| --- | --- |
| **Find** | *"Several agents examine the diff and the surrounding code in parallel."* |
| **Verify** | *"A verification step checks the candidate findings against the code and filters out false positives."* |
| **Rank** | *"The findings that remain are deduplicated and ranked by severity."* |
| **Post** | *"The review posts its results on the pull request."* |

## Why it matters

Local review depends on every developer remembering to run it. A managed reviewer makes review **consistent**: every PR in the repo gets the same baseline check, whether it was written by a senior engineer, a new hire or an agent. Human reviewers can then focus on design, intent and the risky parts.

For this playbook's practice project, you'll mostly use `/code-review`, `/ship` and ultrareview. Understanding the managed option matters when you work in a team. It's often already turned on, and its comments will appear on your PRs.

## How it works

### Availability

- **Plans:** Team and Enterprise. Turned on by **an Owner** of the Claude organization.
- **Hosts:** GitHub, including GitHub Enterprise Server and GitHub Enterprise Cloud with data residency. Other hosts aren't covered. The alternative there is running Claude in your own CI (GitLab CI/CD or GitHub Actions; Phase 8).
- **Not available** to organizations with Zero Data Retention or the HIPAA configuration, with customer-managed encryption keys, or in self-hosted environments.

### What a review posts

- **Inline comments** on the affected lines, with a summary in the review body.
- A **check run** named **Claude Code Review**, with the findings in its details.
- When there are no findings, a note instead, with the check title **Code review found no issues**.

By itself, *"a review doesn't approve or block the pull request."* In repositories that use a **Claude Approvals** policy, its result can count toward approvals.

### What it can access

- **Read-only** access to the repository during a review. It doesn't push commits.
- It reads the diff and the surrounding code. It **doesn't build or run the code**.
- On the PR, it posts comments and the check run, and resolves its own earlier comment threads.

### Review levels

| Level | Description (from the docs) |
| --- | --- |
| **Quick** | "a lighter pass. The fastest level, at the lowest cost." |
| **Standard** | "balanced depth, speed, and cost. The default level." |
| **Deep** | "the most thorough pass. Takes the longest and costs the most." |

The Owner sets a default level for the organization and can override it per repository, including when reviews run. Where reviews run automatically, opening or pushing to a PR can start one (except drafts and forks).

### Triggering and tuning

- **Manual trigger:** someone with write access comments on the PR:

  ```text
  @claude review
  ```

- **Tuning:** *"Tune what gets flagged with `REVIEW.md` and `CLAUDE.md` files in your repository."* The review reads `REVIEW.md` *"from the base or default branch and never from the pull request's own changes"*, so a PR can't weaken its own review.

The same `REVIEW.md` shapes your local `/code-review` too ([5.1](../01-local-code-review/README.md)).

### Comparing the ways to get a review

| You want | Use | Runs |
| --- | --- | --- |
| A quick review of your diff before committing | `/code-review` | Your session, any plan |
| Open the PR, review it, keep fixing checks and comments | `/ship` | Your session |
| A deep, verified bug hunt on a risky change | `/code-review ultra` | Anthropic's cloud |
| Automatic review on every PR for the organization | **Managed Code Review** | Anthropic's infrastructure, Team/Enterprise |
| Review in your own CI on any host | Claude in GitHub Actions or GitLab CI/CD | Your CI (Phase 8) |

### Limits

> "Code Review uses AI to review code and may miss bugs... A review with no findings doesn't mean your code is error-free or secure."

## Hands-on example

Most readers won't be organization Owners. Pick the path that fits you.

**If your organization already uses Code Review:**

1. Open a recent PR in a repository where it runs and find the **Claude Code Review** check run. Read its findings and the inline comments.
2. On your own PR, comment `@claude review` (you need write access) and watch the check run appear.
3. Compare its findings with a local `/code-review` of the same branch.

**If you're on a personal plan (practice project):**

1. Create a `REVIEW.md` at the root of your practice repo with your team-style review priorities, for example:

   ```markdown
   # Review priorities

   - Every new API route must check the caller's role.
   - Database writes must happen inside a transaction.
   - Flag any user input that reaches HTML without escaping.
   ```

2. Commit it to `main` and push it (local reviews read the root `REVIEW.md` from the origin default branch). Then run a local review on a feature branch:

   ```text
   /code-review
   ```

3. Check that the review applies your priorities. The same file would steer the managed reviewer if your organization turned it on later.

## Use cases

| Situation | Best fit |
| --- | --- |
| Solo developer or personal plan | `/code-review` + `/ship` + occasional ultrareview |
| Team wanting a baseline review on every PR | Managed Code Review (an Owner turns it on) |
| Team on GitLab | Claude in GitLab CI/CD (Phase 8) |
| One risky PR needing extra depth | `/code-review ultra` on the PR, or ask an Owner to set the **Deep** level for that repository |
| Repo-specific review priorities | `REVIEW.md` on the default branch |

## Common mistakes

- **Treating the check run as approval** → it doesn't approve or block; branch rules and humans do. **Fix:** keep required human reviews on `main`.
- **Putting review rules in a PR's own `REVIEW.md` change** → it's read from the base branch, not the PR. **Fix:** merge `REVIEW.md` changes first.
- **Assuming "no issues" means safe** → AI review can miss bugs. **Fix:** tests, verification, security scans and human review stay in place.
- **Running every review at Deep** → slower and more expensive. **Fix:** Standard by default; Deep for critical repositories.

## Senior-engineer tips

- **Write `REVIEW.md` once, benefit twice.** It shapes both local `/code-review` and the managed reviewer, so treat it as your team's review guidelines in executable form.
- **Let the bot catch bugs so humans can discuss design.** Agree as a team that human review comments focus on intent, architecture and risk.
- **Watch the signal-to-noise ratio.** If the team ignores the reviewer's comments, tune `REVIEW.md` or the level. A reviewer nobody reads has no value.
- **Combine with Claude Approvals carefully.** If an automated review can count toward approvals, decide deliberately which changes still need a human.

## Try it yourself

- [ ] Skim the [Code Review](https://code.claude.com/docs/en/code-review.md) page so you know the managed reviewer exists (the syllabus asks for a skim). *(done when: you can explain how it differs from `/code-review`)*
- [ ] Write a `REVIEW.md` for your practice project and see it applied by `/code-review`. *(done when: a finding cites one of your priorities)*
- [ ] If your organization uses it, trigger one review with `@claude review`. *(done when: you've read the check run's findings)*

## Check your understanding

1. Who turns on managed Code Review, and on which plans?
2. What are the four stages of a review?
3. Does a Code Review result approve or block a PR?
4. How do you trigger a review manually?
5. Why is `REVIEW.md` read from the base branch and not from the PR?

<details>
<summary>Answers</summary>

1. An Owner of a Claude organization, on Team or Enterprise plans.
2. Find (agents in parallel), verify (filter false positives), rank (deduplicate and order by severity), post (results on the PR).
3. No. By itself it doesn't approve or block; it can count toward approvals only in repos whose Claude Approvals policy uses it.
4. Someone with write access comments `@claude review` on the PR.
5. So a pull request can't change the rules of its own review.

</details>

## Quick reference

| Item | What it does |
| --- | --- |
| Managed Code Review | Organization-level automatic PR review on GitHub (Team/Enterprise) |
| Find → verify → rank → post | How each review runs |
| **Claude Code Review** check run | Where findings appear (plus inline comments) |
| Quick / Standard / Deep | Review levels (Standard is default) |
| `@claude review` | Trigger a review from a PR comment |
| `REVIEW.md`, `CLAUDE.md` | Tune what gets flagged |

## Sources

**Official docs:**

- [Code Review](https://code.claude.com/docs/en/code-review.md): availability, how reviews work, review levels, what a review can access, who controls a review, comparison of review options
- [Review locally with /code-review](https://code.claude.com/docs/en/code-review-local.md): `REVIEW.md` for local reviews; managed Code Review as an Owner-enabled service

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Security model and data usage](../05-security-model-and-data/README.md) · [⬆ Phase 5](../README.md) · [Phase 6: Extending Claude Code: skills, hooks, MCP, plugins ➡](../../06-extending-claude-code/README.md)
