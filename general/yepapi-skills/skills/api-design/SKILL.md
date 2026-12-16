---
name: api-design
description: "REST conventions, Zod validation, and consistent error formats."
homepage: https://yepapi.com/skills/api-design
metadata:
  tags: [api, rest, validation, zod]
---

# API Design

## Rules

- RESTful naming: plural nouns, no verbs — `/users`, `/orders`, not `/getUsers`
- HTTP methods: GET (read), POST (create), PATCH (update), DELETE (remove)
- Input validation with Zod: parse request body before processing
- Consistent error format: `{ error: { code: string, message: string } }`
- Pagination: `?limit=20&offset=0` or cursor-based for large datasets
- Status codes: 200 (ok), 201 (created), 400 (bad request), 401 (unauthorized), 404 (not found), 500 (server error)
- Rate limiting: per-key or per-IP, return `429` with `Retry-After` header
- API versioning via URL prefix: `/v1/resource`

## Avoid

- Verbs in URLs: `/getUser/123` — use `GET /users/123`
- Inconsistent error shapes across endpoints
- Returning 200 for errors with `{ success: false }` — use proper HTTP status codes
- Missing input validation — never trust client input
