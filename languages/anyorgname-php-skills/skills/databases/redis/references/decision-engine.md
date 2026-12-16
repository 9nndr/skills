---
parent-skill: redis
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/databases/redis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Redis for PHP

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Can you install PHP C extensions on the host, and do you need horizontal scale
or high availability beyond a single Redis node?

├── Dataset or write load exceeds one node: → Redis Cluster — data sharded across nodes with hash slots; use hash tags to keep
related keys co-located and accept that multi-key ops must stay in one slot.

├── Can install extensions, single node is enough: → phpredis (C extension) against a single primary — the fastest, lowest-memory
client and the default choice for throughput on one node.

├── Cannot install extensions: → predis (pure PHP) — no extension to compile, easy to deploy on locked-down
managed hosts; accept lower throughput than phpredis.

└── Need failover but data fits one master: → Redis Sentinel with a primary/replica set — automatic failover and read
replicas while the dataset still fits one master's memory.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | phpredis (C extension) | You can install PHP extensions and want the highest throughput and lowest memory<br>per request, especially under PHP-FPM with persistent connections. | The host forbids custom extensions, or you need a pure-PHP dependency you can<br>ship via Composer alone. |
| 2 | predis (pure PHP) | You cannot install C extensions (some managed or serverless PHP hosts) and want<br>a Composer-only dependency that is trivial to deploy. | You are throughput-bound and can install phpredis, which is materially faster and<br>lighter per request. |
| 3 | Redis Cluster | The dataset or write throughput outgrows a single node and you can accept the<br>slot-based constraints on multi-key operations. | Data fits one node — a single primary with replicas is simpler and avoids<br>cross-slot limitations on transactions and pipelines. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A hot key expires and many concurrent requests all miss the cache at once, each<br>recomputing the value and overwhelming the database (a cache stampede). | Recompute under a short-lived lock (`SET lock NX EX`), serve a slightly stale<br>value while one worker refreshes, or add jitter to TTLs so keys do not all expire together. | Under concurrent load on an expiring key, only one recompute hits the database<br>and the others get the cached or in-flight value. |
| The app throws connection refused or timeout errors under load because each<br>request opens a fresh socket and exhausts the server's client limit. | Use `pconnect()` (or a worker connection pool) to reuse sockets, set sane<br>connect/read timeouts, and raise the server `maxclients` if genuinely needed. | `INFO clients` shows a stable connected_clients count and errors disappear under the same load. |
| Data written just before a restart or crash is gone, because persistence is off<br>or RDB snapshots are too infrequent to capture recent writes. | Enable AOF (`appendonly yes`, `appendfsync everysec`) for near write-durability,<br>or tighten RDB `save` points; treat volatile cache data as expendable by design. | After a controlled restart, keys written within the AOF fsync window are present. |
| Latency spikes across all clients because code runs `KEYS pattern*`, which scans<br>the whole keyspace and blocks the single-threaded server. | Replace `KEYS` with `SCAN` and a cursor to iterate in small batches, or model the<br>lookup with a Set/Hash index so you never scan the keyspace at runtime. | Grep the codebase shows no `KEYS` in hot paths and latency stays flat under load. |
| Redis rejects writes with an OOM error once memory fills, because maxmemory is<br>unset or the policy is the default noeviction. | Set `maxmemory` to a safe ceiling and choose an eviction policy (`allkeys-lru`<br>for a pure cache, `volatile-lru` when durable keys share the instance). | `CONFIG GET maxmemory-policy` returns an LRU/LFU policy and writes succeed under memory pressure. |
