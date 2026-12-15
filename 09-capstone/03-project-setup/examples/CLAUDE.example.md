# Standup tracker

A small SaaS app where a team posts daily standup updates and clears blockers.
Spec: SPEC.md. Architecture decisions: docs/adr/ (don't change an accepted one without a new ADR).

## Commands

- Install: `pnpm install`
- Dev server: `pnpm dev` (http://localhost:3000)
- Unit and integration tests: `pnpm test`
- End-to-end tests: `pnpm test:e2e` (needs the dev server running)
- Typecheck: `pnpm typecheck`
- Lint: `pnpm lint`
- New database migration: `pnpm db:migrate --name <change>` (never edit files in prisma/migrations/ by hand)

## Conventions

- Every API error uses `{ "error": { "status", "message", "details?" } }`.
- Every query on team data filters by the current user's team ID.
- Dates are stored in UTC and shown in the user's time zone.
- New behavior starts with a failing test.

## Workflow

- One feature, one branch, one PR. Branch names: `feat/<short-name>`, `fix/<short-name>`.
- Before saying a task is done: run the tests and typecheck, and show the output.
- I review and merge every PR. Never push to main.

## Gotchas

- `pnpm db:seed` deletes all data in the database it points at. Only run it against the local database.
- The email integration runs in test mode locally; real sends need `EMAIL_MODE=live`, which is never set in development.
