---
parent-skill: redis
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Redis for PHP

## Match the maxmemory-policy to the workload

For a pure cache, set `maxmemory` and `maxmemory-policy allkeys-lru` (or
`allkeys-lfu`); for a store mixing cache and durable keys, use `volatile-lru`
so only keys with a TTL are eligible for eviction.

**Why:** The default `noeviction` returns errors on writes once memory is full; an
LRU/LFU policy keeps the cache serving under pressure without dropping keyless data.

## Choose RDB, AOF, or both by durability need

Use RDB snapshots when a cache can tolerate losing the last few minutes on
crash; enable AOF (`appendonly yes`, `appendfsync everysec`) when you need
near write-durability; run both for fast restarts plus a durable log.

**Why:** RDB is compact and fast to load but loses writes between snapshots, while AOF
replays a command log for stronger durability at higher disk cost.

## Reuse connections with pconnect or a pool

Under PHP-FPM, open persistent connections with `pconnect()` (or a pool in
long-running workers) so each request reuses a socket instead of a fresh handshake.

**Why:** A new TCP connect and AUTH per request adds latency and can exhaust the server's
connection limit under load; reuse amortizes that cost.

## Pipeline or MGET batches instead of chatty round-trips

When issuing many commands, batch them with a pipeline (`multi(Redis::PIPELINE)`)
or multi-key ops like `MGET`/`MSET` instead of one blocking call per key.

**Why:** Each command is a network round-trip; pipelining sends them together and reads
replies in one pass, cutting latency from N round-trips to roughly one.
