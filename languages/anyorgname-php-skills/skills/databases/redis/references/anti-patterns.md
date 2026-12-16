---
parent-skill: redis
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Redis for PHP

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing giant blobs or one huge collection in a single key | Big keys make every op on them slow and block the server, replication ships the<br>whole value, and eviction of one key can drop a large slice of state at once. | Split large data into smaller keys or Hash fields, cap collection sizes, and keep<br>values small; store large binaries in object storage and cache only a pointer. |
| Opening a new connection per operation | A fresh TCP connect plus AUTH per call adds latency and exhausts the server's<br>client limit under load, causing intermittent connection errors. | Reuse a persistent connection with `pconnect()` under PHP-FPM, or a shared client<br>or pool in long-running workers, with sane connect and read timeouts. |
| Using Redis as the primary system of record | Redis is memory-first and can drop recent writes on crash depending on<br>persistence config; treating it as the source of truth risks silent data loss. | Keep the durable record in a relational or document database and use Redis as a<br>cache or ephemeral store, rebuildable from the source of truth. |
