# Deploy and rollback plan

Fill this in before your first production deploy. Keep it in `docs/deploy.md`.

## Where it runs

- **Host (free tier):**
- **App URL:**
- **Database:** (provider, plan, region)
- **Environment variables** (names only, never values):
- **How a deploy happens:** (on merge to main / manual)

## Before each deploy

- [ ] CI is green on main (lint, typecheck, tests, Claude review).
- [ ] Any migration in this release has been run against a copy of the data, or is additive only.
- [ ] I know which commit is currently live.

## How to roll back

1. **App:** how to redeploy the previous version on this host (exact steps or command from the host's docs):
2. **Database:** migrations in this project are additive-first (add columns, backfill, then remove later),
   so the previous app version still works with the new schema. If a migration can't be undone that way, write its down-migration here:
3. **Config:** how to restore the previous environment variables:

## After a rollback

- [ ] Confirm the previous version works (sign in, complete the core loop).
- [ ] Open an issue with what went wrong.
- [ ] Fix forward through the normal feature loop, test first.

## Rollback drill

| Date | What I rolled back | Time it took | What I'd change |
| --- | --- | --- | --- |
| | | | |
