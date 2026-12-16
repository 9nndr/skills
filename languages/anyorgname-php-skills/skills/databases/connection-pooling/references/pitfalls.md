---
parent-skill: connection-pooling
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Database Connection Pooling

## Persistent connections turn a scale-out into a connection storm

Enabling persistent connections and then scaling out FPM workers multiplies open
connections (workers x hosts), which can blow past `max_connections` and lock
everyone out.

**Why:** Each worker pins its own connection, so horizontal scaling scales connections, not just throughput.

**Fix:** Cap `pm.max_children`, put an external pooler in front so app scale is decoupled
from backend connections, and monitor `Threads_connected` against the limit.

## Session state leaks across requests on a persistent connection

A persistent connection carries over server-side state — an uncommitted
transaction, `SET` session variables, temp tables, or the current database — into
the next request that reuses it.

**Why:** The socket is not reset between requests, so leftover state silently changes behavior for the following user.

**Fix:** Always commit or roll back before the request ends, avoid relying on session
variables, and reset connection state (or disable persistence) where isolation matters.

## Reusing a dead connection throws "server has gone away"

A cached persistent connection can be closed by the server (idle `wait_timeout`,
restart, failover) while the client still believes it is open, so the next query
fails with error 2006 "MySQL server has gone away".

**Why:** The client library reuses a handle whose underlying socket is already dead.

**Fix:** Keep idle timeouts below `wait_timeout`, enable the client's ping/validation, and
wrap the first query in a reconnect-once retry after a gone-away error.

## Server-side prepared statements break under transaction pooling

In PgBouncer transaction mode (or ProxySQL multiplexing), server-side prepared
statements, `LISTEN/NOTIFY`, advisory locks, and temp tables fail because each
transaction may land on a different backend connection.

**Why:** Transaction pooling assumes no session-scoped state survives between transactions.

**Fix:** Use client-side/emulated prepares, avoid session-scoped features, or switch that
connection to session-mode pooling.
