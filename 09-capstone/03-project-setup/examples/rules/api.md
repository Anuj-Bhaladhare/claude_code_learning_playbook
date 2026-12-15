---
paths:
  - "src/app/api/**/*.ts"
---

# API rules

- Validate every request body with the schemas in `src/lib/schemas/`.
- Validation errors return 422 and list every problem in `details`.
- Check the user's team membership before reading or changing team data.
- Add or update an integration test in `tests/api/` for every changed route.
