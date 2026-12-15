# Daily Claude Code checklist

Print it or pin it. Five habits for every task, two for every day, one for every week.

## Every task

- [ ] **One task, one branch, one session.** `git switch -c ...`, `claude -n <name>`, `/clear` between tasks.
- [ ] **A check exists before implementation starts.** A failing test, a typecheck, or a clear `/verify` target.
- [ ] **Evidence requested.** "Show me the command and its output", not "all tests pass".
- [ ] **I reviewed the diff before it was committed.** `git diff`, `/code-review` for anything non-trivial.
- [ ] **Anything corrected twice went into CLAUDE.md, a skill or a hook.**

## Every day

- [ ] `/usage`: plan bars, recommendations, loops still running.
- [ ] Stop background work I don't need (`/loop`, watches, scheduled tasks).

## Every Monday (10 minutes)

- [ ] Changelog: `/changelog` in a session, or the changelog page.
- [ ] What's new digest: https://code.claude.com/docs/en/whats-new/index.md
- [ ] One thing to try this week:
