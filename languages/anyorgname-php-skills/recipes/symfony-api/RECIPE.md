---
name: symfony-api
description: >-
  Scaffold and harden a production Symfony REST API with JWT authentication, Redis-backed
  rate limiting, and OpenAPI documentation. Use when building or upgrading a Symfony JSON
  API on the 6.4 LTS or 7.x line.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [symfony/routing, symfony/security-jwt, databases/redis, symfony/rate-limiter, api/openapi]
---

<!-- generated: source recipes/symfony-api/recipe.yaml — do not edit -->

# Production Symfony REST API

## When to use

- Greenfield Symfony REST/JSON API
- Hardening an existing Symfony API with auth, throttling, and docs
- SPA or mobile backend on Symfony 6.4 LTS / 7.x

## When NOT to use

- Laravel — use laravel-api
- Full API Platform stack — use a dedicated recipe

## Bundled skills (load in order)

1. **symfony/routing** — Attribute routes and controllers
2. **databases/redis** — Cache and rate-limiter storage
3. **symfony/security-jwt** — Stateless JWT firewall (LexikJWT)
4. **symfony/rate-limiter** — Login and API throttling
5. **api/openapi** — OpenAPI 3 spec + Swagger UI

## Optional skills

- **symfony/controller** — Request payload mapping and responses _(when: Rich controller argument resolution needed)_

## Integration wiring

- **symfony/routing + symfony/security-jwt** — Configure a stateless firewall over the API path; JWT authenticator on protected routes.
- **symfony/rate-limiter + databases/redis** — Use a Redis-backed cache pool as the rate limiter storage.
- **api/openapi + symfony/routing** — Generate the OpenAPI spec from route/controller attributes.

## Alternatives

- [laravel-api](../laravel-api/RECIPE.md)

## Production checklist

- [ ] JWT keys stored outside the repo (env or secrets vault)
- [ ] Firewall is stateless for the API path
- [ ] Rate limiter storage is Redis, not filesystem
- [ ] OpenAPI spec matches the deployed routes
- [ ] Tests cover 401/403/429 responses
