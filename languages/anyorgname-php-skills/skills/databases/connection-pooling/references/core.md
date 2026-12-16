---
parent-skill: connection-pooling
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Database Connection Pooling

## Add an external pooler to multiplex many clients

When many app instances need few concurrent server connections, put an external
pooler (ProxySQL for MySQL, PgBouncer for Postgres, RDS Proxy on AWS) in front
so hundreds of clients share a small warm backend pool.

**Why:** A dedicated pooler multiplexes far more efficiently than per-worker persistent
connections and protects the database from connection storms during deploys or spikes.

## Match pooling mode to session-state usage

Use transaction-level pooling (PgBouncer transaction mode / ProxySQL multiplex)
for maximum reuse only if the app avoids session-scoped state — prepared
statements pinned to a session, temp tables, `SET` variables, advisory locks.
Otherwise use session-level pooling.

**Why:** Transaction pooling hands a different backend connection per transaction, so
anything tied to a session leaks across clients or vanishes unexpectedly.

## Bound idle lifetime and validate stale connections

Keep the connection idle timeout on the pooler shorter than the database's
`wait_timeout`, and validate or reconnect on a "server has gone away" error so a
request never inherits a dead persistent socket.

**Why:** A persistent connection can be killed server-side while the client still caches
it; the next request then fails on a stale handle unless it is validated or retried.

## Use an in-process pool in long-running workers

In Swoole/RoadRunner/Octane workers, hold a real in-process connection pool and
return each connection after use, rather than opening a connection per job.

**Why:** Long-lived workers can keep a genuine pool in memory, giving fast checkout
without the per-worker single-socket limit of FPM persistent connections.
