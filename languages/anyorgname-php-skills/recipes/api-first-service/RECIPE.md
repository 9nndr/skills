---
name: api-first-service
description: >-
  Framework-agnostic API service built contract-first: OpenAPI spec, JWT auth, rate
  limiting, and security tests. Use when the API contract drives development independent of
  framework.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [api/openapi, security/jwt-php, security/rate-limiting, testing/security-testing]
---

<!-- generated: source recipes/api-first-service/recipe.yaml — do not edit -->

# API-first PHP service

## Bundled skills (load in order)

1. **api/openapi** — Contract-first OpenAPI 3 spec
2. **security/jwt-php** — Stateless authentication
3. **security/rate-limiting** — Abuse protection
4. **testing/security-testing** — Contract + security tests

## Integration wiring

- **api/openapi + testing/security-testing** — Validate requests/responses against the OpenAPI contract in tests.
- **security/jwt-php + security/rate-limiting** — Throttle token issuance to slow credential stuffing.

## Production checklist

- [ ] Contract is the source of truth
- [ ] All mutating endpoints require auth
- [ ] Security tests cover 401/403/429
