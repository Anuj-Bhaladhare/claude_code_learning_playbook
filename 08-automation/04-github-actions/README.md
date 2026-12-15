# 8.4 GitHub Actions

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 4 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~14 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- **Claude Code GitHub Actions** (`anthropics/claude-code-action@v1`) runs Claude Code inside your repository's workflows. Mention **`@claude`** in an issue or PR comment and Claude analyzes, implements, pushes commits and replies in a comment.
- **Quick setup:** run **`/install-github-app`** in Claude Code (needs repo admin rights, `gh` signed in, and a github.com repo). It installs the **Claude GitHub App**, saves a secret and opens a PR with the workflow files. **Merge that PR** to turn it on.
- **Credentials:** a subscription token (`CLAUDE_CODE_OAUTH_TOKEN`, made with `claude setup-token`, uses your Pro plan) or an API key (`ANTHROPIC_API_KEY`, API billing). Always stored as a **GitHub secret**, never in the repo.
- Two modes: **interactive** (no `prompt`: waits for `@claude`) and **automation** (with a `prompt`: runs on any event, such as a schedule). Only users with **write access** can trigger it, and bots are rejected unless allowed.
- Each run costs **Actions minutes** plus tokens. Cap it with `--max-turns` in `claude_args` and a job timeout. And **protect `main`**: Claude opens PRs; you merge.

## What it is

In plain words: the same Claude Code you run in the terminal, running in GitHub's CI instead, started by a comment or an event. You write *"@claude fix the TypeError in the user dashboard component"* on an issue, and a few minutes later there's a branch and a PR.

The docs: *"Claude Code GitHub Actions is a GitHub Action that runs Claude Code inside your repository's workflows. Mention `@claude` in a pull request or issue comment to have Claude analyze code, implement changes, and push commits. You can also give the Claude Code GitHub Action a prompt to run automatically on any GitHub event."*

Terms:

- **GitHub App:** the Claude app installed on your repository. It gives the action permission to read and write code, issues and PRs.
- **Workflow:** a YAML file in `.github/workflows/` that says when the action runs.
- **Secret:** an encrypted value in your repo or organization settings, referenced as `${{ secrets.NAME }}`.

How it compares to what you already know:

| | Runs where | Started by | Best for |
| --- | --- | --- | --- |
| `/ship` and `/steward` ([5.2](../../05-review-prs-and-security/02-ship-and-steward/README.md)) | Your session | You | Your own PR |
| Cloud scheduled task ([8.3](../03-cloud-scheduled-tasks/README.md)) | Anthropic's cloud | Schedule, API, GitHub event | Recurring jobs as you |
| **GitHub Actions** | **Your CI runners** | **`@claude` or any workflow event** | **Anyone on the team asking Claude, versioned with your workflows** |
| Managed Code Review ([5.6](../../05-review-prs-and-security/06-managed-code-review/README.md)) | Anthropic | Every PR | Organization-wide review without a workflow |

## Why it matters

A small team gets a steady stream of small issues: a typo in an error message, a missing null check, "add a loading state to this button". Each takes a developer 20 minutes of context switching for 2 minutes of change.

With `@claude` on the issue, the person who reported it can ask for the fix right there. Claude opens a PR, CI runs on it, and a developer reviews a ready change instead of starting from scratch. Because the workflow is a file in the repo, its permissions and limits are reviewed like any other code.

## How it works

```mermaid
sequenceDiagram
    participant U as You (write access)
    participant GH as GitHub
    participant A as claude-code-action
    U->>GH: "@claude fix the null check in issue #42"
    GH->>A: issue_comment event (workflow runs)
    A->>A: check: write access? not a bot?
    A->>GH: progress comment, then branch + commits
    GH->>U: PR ready for review
    U->>GH: review, CI, merge
```

### Quick setup with `/install-github-app`

Requirements: admin access to the repository, the GitHub CLI installed and signed in (`gh auth login`), and a github.com repository (GitLab and Bitbucket remotes are refused).

1. In the repo, start `claude` and run:

   ```text
   /install-github-app
   ```

2. Install the **Claude GitHub App** in your browser and give it access to the repo. Press `Enter` back in Claude Code.
3. Select **Set up GitHub Actions workflows**. Keep the `@claude` mentions workflow; deselect the PR review workflow if you don't want every PR reviewed.
4. **Choose a credential:** a long-lived token from your Claude subscription, or an API key. It's saved as the repository secret `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`.
5. Select **Yes, make these changes**. Claude Code pushes a branch with the workflow files and opens a PR for you to create.
6. **Create and merge that PR.** The workflows aren't active until they're on the default branch.

### Manual setup

If you don't run Claude Code locally, or the command fails:

1. Install the Claude GitHub App on the repo. The action relies on its **Contents**, **Issues** and **Pull requests** read-and-write permissions.
2. Add a secret: `ANTHROPIC_API_KEY` (from the Claude Console) or `CLAUDE_CODE_OAUTH_TOKEN` (run `claude setup-token` locally; Pro, Max, Ultra, Team or Enterprise).
3. Copy the workflow file into `.github/workflows/`.

### The workflow

The docs' `@claude` workflow:

```yaml
name: Claude Code
on:
  issue_comment:
    types: [created]
  pull_request_review_comment:
    types: [created]
jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 1
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

For a subscription token, replace the last line with `claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}`. The `if:` line avoids starting a runner for comments without `@claude`.

### Action inputs you'll use

| Input | Purpose |
| --- | --- |
| `prompt` | Instructions or a skill (`/skill-name`). **Omit it** for `@claude` mode |
| `claude_args` | CLI arguments, such as `--max-turns 5 --allowedTools "..."` ([8.1](../01-headless-mode/README.md)) |
| `anthropic_api_key` / `claude_code_oauth_token` | Credential, from a secret |
| `settings` | Claude Code settings as JSON or a file path, such as `permissions.allow` rules |
| `plugin_marketplaces`, `plugins` | Install plugins before running ([6.6](../../06-extending-claude-code/06-plugins-and-marketplaces/README.md)) |
| `trigger_phrase` | Default `@claude` |
| `github_token` | Omit it, so the action authenticates as the Claude GitHub App |

### Interactive vs automation mode

- **Interactive** (no `prompt`): Claude waits for `@claude` in a comment, a review, or a new issue's title or body. Results appear as a comment.
- **Automation** (with `prompt`): runs on whatever event the workflow uses, with no mention needed. Results go to the run log by default. The docs' daily report example uses `on: schedule` with `cron: "0 9 * * *"` (UTC). GitHub runs scheduled workflows only from the default branch.

### Who can trigger runs

Two checks run first, and the run fails if either rejects the user:

- **Write access:** on issue and PR events, the person must have write access to the repo (exceptions: `allowed_non_write_users` with your own `github_token`).
- **Human actor:** bots are rejected unless listed in `allowed_bots`, *"which keeps bots from triggering Claude in a loop."*

On public repositories, GitHub withholds secrets from runs triggered by **fork** PRs, so those runs don't get your credential.

### Billing and cost

Each run uses:

- **GitHub Actions minutes** on GitHub-hosted runners.
- **Tokens:** with `CLAUDE_CODE_OAUTH_TOKEN`, *"runs use your Claude subscription instead of API billing"*. With an API key, tokens are billed per use.

The docs' ways to keep cost down:

- Write specific `@claude` requests, so Claude needs fewer turns.
- Keep `CLAUDE.md` concise: *"Claude reads it on every run."*
- Set `--max-turns` in `claude_args`.
- Set workflow-level timeouts.
- Use GitHub's concurrency controls to limit parallel runs.

For shared team use, the docs recommend an **API key** over an OAuth token, because the OAuth token is tied to the subscription of whoever ran `claude setup-token`.

### Security

- *"Never commit API keys or OAuth tokens directly to your repository. Always store them as GitHub Secrets."*
- *"Grant the workflow only the permissions it needs, and review Claude's changes before merging."*
- The Claude GitHub App's full permission set is broad (it's shared by all Claude GitHub features). If your organization needs fewer permissions, the docs describe making a custom GitHub App with only Contents, Issues and Pull requests.
- **Protect `main`.** Claude pushes branches and opens PRs. A branch rule requiring review means nothing reaches `main` without a person ([8.6](../06-unattended-run-safety/README.md)).

## Hands-on example

The syllabus exercise: install the app on your practice repo and merge one `@claude` PR after your own review.

**1. Install** with `/install-github-app` (steps above). Choose the subscription token to keep it on your Pro plan. Create and merge the setup PR.

**2. Add cost guards.** Compare the generated `.github/workflows/claude.yml` with [examples/claude.yml](examples/claude.yml). The example adds `timeout-minutes: 30` to the job and `claude_args: "--max-turns 15"` to the action. Add the same to your file in a small PR.

**3. Open an issue** with a small, clear task:

```text
Title: Show "No projects yet" on the empty projects page

The projects page is blank when a user has no projects. Show the text
"No projects yet" with a "Create project" button that links to /projects/new.
Add a test for the empty state.
```

**4. Ask Claude** in a comment on the issue:

```text
@claude implement this issue. Follow CLAUDE.md, add the test, and open a PR.
```

Claude replies with a progress comment and updates it as it works. Watch the run in the repo's **Actions** tab.

**5. Review the PR** as you would a colleague's: read the diff, check CI, run `/code-review` locally if you like ([5.1](../../05-review-prs-and-security/01-local-code-review/README.md)). Ask for changes with another `@claude` comment on the PR:

```text
@claude use the existing EmptyState component instead of a new div
```

**6. Merge it yourself.**

**If Claude doesn't respond:** check the app is installed on the repo, workflows are enabled, the secret exists, the comment says `@claude` (not `/claude` or `@claude-bot`), and you have write access.

## Use cases

| Situation | Setup |
| --- | --- |
| Small issues anyone on the team can hand to Claude | `@claude` workflow (interactive mode) |
| A question about the code, answered in the PR | `@claude how should I implement user authentication for this endpoint?` |
| Automatic review on every PR | The review workflow with the `code-review` plugin and `--comment` |
| A daily summary of commits and open issues | Automation mode with `on: schedule` |
| Running a project skill in CI | `prompt: "/skill-name"` after `actions/checkout` |

## Common mistakes

- **Not merging the setup PR.** → Nothing happens on `@claude`. **Fix:** workflows run only from the default branch; merge it.
- **Committing a key to the repo.** → Anyone with read access has it. **Fix:** secrets only; rotate any leaked key in the Claude Console.
- **No turn cap or timeout.** → A confused run uses minutes and tokens until something stops it. **Fix:** `--max-turns` and `timeout-minutes`.
- **Passing `github_token: ${{ secrets.GITHUB_TOKEN }}`.** → CI doesn't run on Claude's commits, because GitHub doesn't trigger workflows on commits made with the default token. **Fix:** omit it so the action uses the Claude GitHub App.
- **Vague requests** ("@claude make this better"). → Many turns, unfocused changes. **Fix:** say the file, the behavior and what done looks like, as in [4.7](../../04-everyday-engineering-workflow/07-prompting-habits/README.md).
- **A personal OAuth token for the whole organization.** → It's tied to one person's subscription. **Fix:** an API key in an organization secret for shared use.

## Senior-engineer tips

- **`CLAUDE.md` is your CI config too.** Every run reads it. Your conventions, test commands and "never" rules apply to `@claude` PRs only if they're in there.
- **Treat `@claude` PRs like a junior colleague's PRs.** Same review, same CI, same bar. The person who asked isn't the reviewer.
- **Write issues Claude can finish.** Clear acceptance criteria in the issue make the PR better than any clever comment.
- **Limit who and how often.** The default write-access check and GitHub concurrency controls keep usage predictable. Don't loosen them casually.
- **Keep the workflow small.** Each extra tool you allow in `claude_args` is a permission. Add them when a run fails without them, not in advance.

## Try it yourself

- [ ] Install the GitHub app and workflows with `/install-github-app`, and merge the setup PR. *(done when: `.github/workflows/claude.yml` is on `main`)*
- [ ] Add `--max-turns` and `timeout-minutes` to the workflow. *(done when: the change is merged)*
- [ ] Get one issue implemented by `@claude`, review it, request one change with another `@claude` comment, and merge it yourself. *(done when: the PR is merged and you've written down what you changed in review)*
- [ ] Optional: add the PR review workflow and compare its findings with your own review. *(done when: you've decided whether to keep it)*

## Check your understanding

1. What does `/install-github-app` set up, and what must you do afterwards?
2. What's the difference between a workflow with a `prompt` input and one without?
3. Who can trigger a run with an `@claude` comment by default?
4. Your `@claude` PR's commits don't trigger CI. What's a likely cause?
5. What does a run cost you with `CLAUDE_CODE_OAUTH_TOKEN`, and with `ANTHROPIC_API_KEY`?

<details>
<summary>Answers</summary>

1. The Claude GitHub App on the repo, a credential secret, and a PR with the workflow files. You must create and merge that PR.
2. Without `prompt`, Claude waits for the `@claude` trigger phrase (interactive mode). With `prompt`, it runs on the workflow's event with no mention (automation mode).
3. Users with write access to the repository. Bots are rejected unless listed in `allowed_bots`.
4. The workflow passes `github_token: ${{ secrets.GITHUB_TOKEN }}`; GitHub doesn't trigger workflows on commits made with that token. Remove it so the action uses the Claude GitHub App.
5. Both use GitHub Actions minutes. With the OAuth token, tokens come from your Claude subscription; with an API key, they're billed per use.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `/install-github-app` | Quick setup: app, secret, workflow PR |
| `claude setup-token` | Make a subscription token for CI |
| `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_API_KEY` | Secret names |
| `anthropics/claude-code-action@v1` | The action |
| `prompt`, `claude_args`, `settings`, `plugins` | Main inputs |
| `claude_args: "--max-turns 15"`, `timeout-minutes` | Cost guards |
| `@claude <request>` | Trigger in an issue or PR comment |
| `trigger_phrase`, `allowed_bots`, `allowed_non_write_users` | Who and what triggers |
| `@beta` → `@v1`, `direct_prompt` → `prompt` | Upgrading old workflows |

## Sources

**Official docs:**

- [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions.md): what it does, quick and manual setup, app permissions, interactive and automation modes, who can trigger runs, example workflows, inputs, `claude_args`, cost, security, best practices, troubleshooting, upgrading from beta
- [CLI reference](https://code.claude.com/docs/en/cli-reference.md): `claude setup-token`

**Video companion (Udemy):** no dedicated lecture.

---

[⬅ Cloud scheduled tasks (routines)](../03-cloud-scheduled-tasks/README.md) · [⬆ Phase 8](../README.md) · [The Agent SDK ➡](../05-agent-sdk/README.md)
