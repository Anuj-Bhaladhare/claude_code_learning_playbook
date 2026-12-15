# TaskFlow — notes for Claude

<!-- Example project CLAUDE.md for the playbook's practice SaaS app.
     Copy it to your repo root as CLAUDE.md and replace every line with your own facts.
     HTML comments like this one are stripped before Claude sees the file. -->

## Commands

- Install: `pnpm install`
- Dev server: `pnpm dev` (web on :3000, API on :4000)
- All tests: `pnpm test`
- One test file: `pnpm vitest run path/to/file.test.ts`
- Typecheck: `pnpm typecheck`
- Lint: `pnpm lint --fix`
- DB migrations: `pnpm db:migrate` (needs `DATABASE_URL`, see `.env.example`)

Run typecheck and the affected tests before saying a task is done.

## Conventions

- Use pnpm, never npm or yarn.
- API errors go through `src/lib/errors.ts`; never throw raw strings.
- New API routes follow the pattern in `src/api/routes/projects.ts`.
- React components: function components with named exports.

## Things the code won't tell you

- `src/legacy/billing/` is frozen: the billing team owns it. Read it, don't change it.
- `User.isAdmin` is misleading: real permissions come from `src/auth/roles.ts`.
- We decided (Nov 2026) to drop the v1 REST API. Don't add endpoints under `src/api/v1/`.
- Integration tests need a running Postgres: `docker compose up -d db`.
