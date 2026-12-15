---
type: llm
---

PASS if the not-found response uses the shape { "error": { "status": 404, "message": ..., "details": ... } }.
FAIL if the error response uses any other shape, or if no not-found response is shown.
