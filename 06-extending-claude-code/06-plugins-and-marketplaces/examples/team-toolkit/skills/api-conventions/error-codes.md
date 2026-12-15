# Error codes

| Status | When |
| --- | --- |
| 400 | The request is malformed (bad JSON, wrong content type) |
| 401 | No valid session |
| 403 | Signed in, but not allowed to do this |
| 404 | The resource doesn't exist or isn't visible to this user |
| 409 | Conflict, such as a duplicate email |
| 422 | Validation failed; list every problem in `details` |
