---
name: api-conventions
description: REST API conventions for this project. Use when adding or changing an endpoint, a route handler, a request or response schema, or an API error.
---

# API conventions

Follow these rules for every endpoint in `src/api/`.

## Routes

- Plural nouns for collections: `/projects`, `/projects/:id/members`.
- No verbs in paths. Use the HTTP method instead.

## Validation

- Validate every request body with the schema in `src/api/schemas/`.
- Return `422` with every problem listed, not just the first.

## Errors

Every error response uses this shape:

```json
{ "error": { "status": 404, "message": "Project not found", "details": [] } }
```

## Before you finish

- Add or update a test in `src/api/__tests__/` for each changed endpoint.
- For the full list of error codes, see [error-codes.md](error-codes.md).
