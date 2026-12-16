---
name: laravel-queue-worker
description: >-
  Reliable Laravel background processing: Redis-backed queues, container-resolved jobs,
  retries and failure handling. Use when adding async work to a Laravel app.
license: MIT
metadata:
  type: solution-recipe
  version: "1.0.0"
  status: stable
  skills-required: [laravel/service-container, databases/redis, laravel/queues]
---

<!-- generated: source recipes/laravel-queue-worker/recipe.yaml — do not edit -->

# Laravel background worker

## Bundled skills (load in order)

1. **laravel/service-container** — Resolve job dependencies
2. **databases/redis** — Queue backend and locks
3. **laravel/queues** — Jobs, workers, retries, failed jobs

## Integration wiring

- **laravel/queues + databases/redis** — Use the Redis driver; size retry_after above the longest job runtime.

## Production checklist

- [ ] retry_after > longest job runtime
- [ ] Failed jobs table configured
- [ ] Not using the sync driver in production
