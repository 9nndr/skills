---
name: bitrix-rest-api
description: >-
  Expose Bitrix data over a D7 REST API with tagged caching, event-driven invalidation, and
  JWT auth for external consumers. Use when integrating a Bitrix portal with external apps.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [bitrix/d7-orm-queries, bitrix/d7-events, bitrix/cache-layers, security/jwt-php]
---

<!-- generated: source recipes/bitrix-rest-api/recipe.yaml — do not edit -->

# Bitrix D7 REST API

## Bundled skills (load in order)

1. **bitrix/d7-orm-queries** — D7 ORM data access
2. **bitrix/cache-layers** — Tagged/managed caching of responses
3. **bitrix/d7-events** — Event-driven cache invalidation
4. **security/jwt-php** — Auth for external API consumers

## Integration wiring

- **bitrix/cache-layers + bitrix/d7-events** — Invalidate tagged cache on entity events.
- **bitrix/d7-orm-queries + security/jwt-php** — Authorize before serving ORM-backed data.

## Production checklist

- [ ] Tagged cache invalidated on writes
- [ ] JWT validated on every external call
- [ ] No legacy CIBlockElement in new endpoints
