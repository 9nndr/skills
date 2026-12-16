---
name: wordpress-headless
description: >-
  Expose WordPress as a headless JSON API with custom post types, secure REST routes, JWT
  auth, and an OpenAPI contract. Use when building a decoupled front end (SPA/mobile) on
  WordPress.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [wordpress/plugin-structure, wordpress/custom-post-types, wordpress/rest-api, security/jwt-php, api/openapi]
---

<!-- generated: source recipes/wordpress-headless/recipe.yaml — do not edit -->

# Headless WordPress API

## Bundled skills (load in order)

1. **wordpress/plugin-structure** — Plugin scaffold that registers routes and types
2. **wordpress/custom-post-types** — Content models exposed over REST
3. **wordpress/rest-api** — Custom REST routes with permission callbacks
4. **security/jwt-php** — Token auth for API consumers
5. **api/openapi** — OpenAPI 3 contract for the headless API

## Integration wiring

- **wordpress/rest-api + security/jwt-php** — Protect write routes with JWT; keep read routes public or nonce-gated.
- **wordpress/custom-post-types + wordpress/rest-api** — Set show_in_rest and register REST fields for each CPT.

## Production checklist

- [ ] Every REST route has a permission_callback
- [ ] JWT secret in wp-config, not committed
- [ ] OpenAPI spec matches registered routes
