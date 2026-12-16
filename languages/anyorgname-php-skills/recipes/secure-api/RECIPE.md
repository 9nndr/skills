---
name: secure-api
description: >-
  A framework-agnostic security overlay for any PHP API: OWASP Top 10 review, JWT
  authentication, rate limiting, documented contracts, and security tests. Compose on top of
  a framework recipe (laravel-api / symfony-api) to harden it.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [security/owasp-top-10-php, security/jwt-php, security/rate-limiting, api/openapi, testing/security-testing]
---

<!-- generated: source recipes/secure-api/recipe.yaml — do not edit -->

# Security-hardened API overlay

## When to use

- Hardening an existing PHP API regardless of framework
- Security review pass before a production launch
- Adding auth, throttling, and security tests as a unit

## When NOT to use

- Greenfield scaffolding — start from laravel-api or symfony-api, then add this
- Non-API PHP applications

## Bundled skills (load in order)

1. **security/owasp-top-10-php** — Threat model and OWASP Top 10 mitigations
2. **security/jwt-php** — Stateless authentication
3. **security/rate-limiting** — Brute-force and abuse protection
4. **api/openapi** — Documented, validated API contract
5. **testing/security-testing** — Automated security tests (authz, injection, 401/403/429)

## Integration wiring

- **security/jwt-php + security/rate-limiting** — Throttle auth endpoints; rate-limit token issuance to slow credential stuffing.
- **security/owasp-top-10-php + testing/security-testing** — Turn each identified OWASP risk into a failing security test, then fix.
- **api/openapi + testing/security-testing** — Validate requests/responses against the OpenAPI contract in tests.

## Production checklist

- [ ] OWASP Top 10 reviewed with evidence per category
- [ ] All state-changing endpoints require auth
- [ ] Rate limits on auth, write, and search endpoints
- [ ] Security tests cover 401/403/429 and injection
- [ ] No secrets in code or logs
