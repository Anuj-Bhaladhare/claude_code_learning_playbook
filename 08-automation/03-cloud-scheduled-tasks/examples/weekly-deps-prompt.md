Weekly dependency update for this repository.

1. Install dependencies with `pnpm install`.
2. Run `pnpm outdated`. Pick only patch and minor updates. Skip major versions.
3. Update those packages, then run `pnpm test` and `pnpm tsc --noEmit`.
4. If any check fails, undo the package that caused it and note it.
5. If at least one update passed every check, push a branch named
   `claude/deps-YYYY-MM-DD` and open a pull request titled
   "chore: weekly dependency updates". In the description, list each package
   with its old and new version, and the output of the test and typecheck runs.
6. If nothing could be updated, don't open a pull request. End with one line:
   "No safe updates this week."

Rules:
- Never push to main. Never force-push. Never merge.
- Don't change application code. Only package.json and the lockfile.
- Done means: an open PR with passing checks, or the one-line message above.
