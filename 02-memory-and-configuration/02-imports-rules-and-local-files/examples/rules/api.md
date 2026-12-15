---
paths:
  - "src/api/**/*.ts"
---

# API rules

- Validate every request body with the schemas in `src/api/schemas/` before using it.
- Return errors through `src/lib/errors.ts` so every error has the shape `{ "error": { "status", "message" } }`.
- Every new endpoint gets a test in `src/api/__tests__/` that covers the success case and one error case.
- When you add or change an endpoint, update the endpoint table in `docs/api.md`.
