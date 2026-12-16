---
parent-skill: redis
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Redis for PHP

## Recipe: Cache Aside

1. Compose a namespaced, versioned key (`user:v1:42:profile`) and `GET` it; on a hit,
decode and return the cached value without touching the database.
   - Verify: A warm key returns from Redis and the database query is skipped.
2. On a miss, take a short `SET lock NX EX` so only one worker recomputes, load from
the database, then `SET key value EX <ttl>` (add jitter) and release the lock.
   - Verify: Concurrent misses trigger one database load and the value is stored with a TTL.
3. When the underlying record changes, `DEL` the cache key (or bump the key version)
inside the same write path so the next read repopulates fresh data.
   - Verify: Updating the record makes the next read miss the cache and reload from the database.

## Recipe: Configure Client

1. Install the phpredis extension (`pecl install redis`), then in code `pconnect()`
to the host and `AUTH` if required, setting connect and read timeouts.
   - Verify: `$redis->ping()` returns true and the connection is persistent across requests.
2. In redis.conf set `maxmemory` to a safe ceiling, choose `maxmemory-policy`
(allkeys-lru for cache), and set persistence (RDB save points and/or `appendonly yes`).
   - Verify: `CONFIG GET maxmemory` and `maxmemory-policy` return the intended values.
3. Run a smoke test that writes and reads a TTL key, then check `INFO` for
used_memory, evicted_keys, and connected_clients to confirm healthy operation.
   - Verify: The smoke key round-trips, expires on schedule, and INFO shows stable memory and client counts.
