---
name: laravel-api
description: >-
  Scaffold and harden a production Laravel REST API with JWT authentication, Redis caching,
  rate limiting, and OpenAPI documentation. Use when building or upgrading a Laravel JSON
  API, BFF, or mobile backend.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [laravel/routing, security/jwt-php, databases/redis, laravel/rate-limiting, api/openapi]
---

<!-- generated: source recipes/laravel-api/recipe.yaml — do not edit -->

# Production Laravel REST API

## When to use

- Greenfield Laravel REST/JSON API
- Hardening an existing API with auth, cache, throttling, and docs
- Mobile or SPA backend on Laravel

## When NOT to use

- Bitrix or WordPress — use bitrix or wordpress recipes
- GraphQL-only API

## Bundled skills (load in order)

1. **laravel/routing** — HTTP routes, api middleware group, route model binding
2. **databases/redis** — Cache, session, and rate-limiter store
3. **security/jwt-php** — Stateless JWT auth for API consumers
4. **laravel/rate-limiting** — Per-route and per-user throttling
5. **api/openapi** — OpenAPI 3 spec generation and Swagger UI

## Optional skills

- **laravel/queues** — Async jobs when the API dispatches work _(when: API triggers background processing)_

## Integration wiring

- **laravel/routing + security/jwt-php** — Register JWT middleware on the `api` route group; exclude login/refresh routes.
- **laravel/rate-limiting + databases/redis** — Point the RateLimiter store at Redis in config/cache.php.
- **api/openapi + laravel/routing** — Generate the OpenAPI spec from route attributes or L5-Swagger config.

## Alternatives

- [symfony-api](../symfony-api/RECIPE.md)

## Production checklist

- [ ] JWT secret in env, never committed
- [ ] Rate limits on auth and write endpoints
- [ ] OpenAPI spec matches deployed routes
- [ ] Redis connection pooled and monitored
- [ ] API tests cover 401/403/429 responses
