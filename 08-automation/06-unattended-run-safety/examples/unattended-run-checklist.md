# Unattended run checklist

Fill this in before any Claude Code run that nobody will watch:
a headless script, a scheduled task, a GitHub Actions workflow or an Agent SDK job.
The five questions come from the official Best practices page.

**Run name:**
**Where it runs:** (`claude -p` script / `/loop` / Desktop task / cloud task / GitHub Actions / Agent SDK)
**Started by:** (me / schedule / event / API call)

## 1. Does it know what done looks like?

- [ ] Done condition, in one sentence:
- [ ] Where it's written: (prompt / SPEC.md / failing test / `/goal`)

## 2. Can it check its own work?

- [ ] Check it runs: (test command / typecheck / `Stop` hook / review step)
- [ ] The result is machine-readable: (OK/FAIL line / `--json-schema` / exit code)

## 3. What's it allowed to touch?

- [ ] Tools: (`--allowedTools ...` / `allowed_tools` / workflow `claude_args`)
- [ ] Permission mode: (`dontAsk` / `acceptEdits` / `auto`)
- [ ] Deny rules for secrets: (`Read(./.env)` ...)
- [ ] Isolation: (branch / worktree / sandbox / container)
- [ ] The only branch it may push to:
- [ ] Connectors or MCP servers it doesn't need are removed

## 4. What stops it?

- [ ] Turn cap: `--max-turns`
- [ ] Spend cap: `--max-budget-usd` / plan limits
- [ ] Time cap: (`timeout-minutes` / job timeout)

## 5. Where does the result go, and who signs off?

- [ ] Output: (PR / comment / summary / file)
- [ ] Person who approves the merge or deploy:
- [ ] `main` is protected by a rule this run can't bypass (tested)

## First runs

| Run | Date | Did what I expected? | What I changed after |
| --- | --- | --- | --- |
| 1 | | | |
| 2 | | | |
| 3 | | | |

Trust it unattended only after three good runs.
