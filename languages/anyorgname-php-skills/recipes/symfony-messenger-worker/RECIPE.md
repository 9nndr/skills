---
name: symfony-messenger-worker
description: >-
  Symfony async worker: a curated bundle of 3 skills. Use when building or reviewing a
  symfony project of this shape.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [symfony/dependency-injection, databases/redis, symfony/rate-limiter]
---

<!-- generated: source recipes/symfony-messenger-worker/recipe.yaml — do not edit -->

# Symfony async worker

## Bundled skills (load in order)

1. **symfony/dependency-injection** — DI container
2. **databases/redis** — Transport backend
3. **symfony/rate-limiter** — Throttling

## Production checklist

- [ ] All 3 bundled skills reviewed
- [ ] Load order respects prerequisites
- [ ] Tests cover the critical path
