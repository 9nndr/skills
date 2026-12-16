---
parent-skill: redis
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Redis for PHP

## Using KEYS in production blocks the server

Calling `KEYS pattern*` (or `SMEMBERS` on a huge set) scans the whole keyspace in
one blocking pass, freezing the single-threaded server for every other client.

**Why:** Redis processes commands one at a time, so a full scan stalls all concurrent requests.

**Fix:** Iterate with `SCAN`/`HSCAN`/`SSCAN` using a cursor and small COUNT, or maintain a
purpose-built index Set instead of scanning at runtime.

## Cache keys without TTL leak memory

Writing cache entries with no expiry lets the keyspace grow without bound until
Redis hits maxmemory and either evicts unpredictably or rejects writes.

**Why:** Redis never removes a key on its own without a TTL or an eviction policy that targets it.

**Fix:** Always `SET ... EX <seconds>` (or `SETEX`) for cache data, and configure an
eviction policy so keyless growth cannot OOM the instance.

## Non-atomic check-then-set races between requests

Reading a key, deciding in PHP, then writing it back (e.g. GET then SET for a lock
or counter) races when two requests interleave and both act on the same stale read.

**Why:** The gap between read and write lets a concurrent client change the value, corrupting locks and counters.

**Fix:** Use atomic primitives — `INCR`/`INCRBY` for counters, `SET key val NX EX` for
locks, or a Lua script via `EVAL` for multi-step logic that must be atomic.

## Mismatched serialization corrupts cached values

Writing values with one serializer (PHP `serialize`, JSON, igbinary) and reading
with another — or mixing phpredis `OPT_SERIALIZER` settings — returns garbage or
errors on read.

**Why:** Redis stores opaque bytes, so writer and reader must agree on the encoding.

**Fix:** Pick one serialization strategy per key namespace, set the phpredis serializer
consistently, and version or prefix keys when you change the format.
