---
parent-skill: queues
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laravel Queues

## Notes

- **Laravel 13 tightens queued job serialization** — Laravel 13 serializes queued job properties more strictly; ensure
constructor arguments are serializable or guard with `WithoutOverlapping`.
- **Job batching available from Laravel 8** — `Bus::batch()` with `then`/`catch`/`finally` callbacks and a batches table has
been available since Laravel 8 and is supported across the 10.x–12.x range.
- **ShouldBeUnique available from Laravel 8** — The `ShouldBeUnique` interface with `uniqueId()` and `uniqueFor()` is available
from Laravel 8 and requires a cache driver that supports locks (Redis, Memcached).
