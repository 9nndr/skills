---
parent-skill: connection-pooling
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/databases/connection-pooling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Database Connection Pooling

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Opening a new connection per query or per function | Connecting per query multiplies latency and connection count, the exact cost pooling exists to remove. | Create one connection per request (or check out from a pool), inject it, and<br>reuse it for all queries in that request. |
| Persistent connections without resetting transaction state | Persistence reuses the exact server session, so an unfinished transaction or stray SET bleeds into the next user. | Ensure every request commits/rolls back and clears session state before it<br>returns, or use a pooler that resets the connection on checkin. |
| An unbounded pool sized to peak concurrency | Past a point more connections add context-switching and lock contention, lowering throughput instead of raising it. | Set a bounded pool near the database's optimal concurrency (often a small<br>multiple of CPU cores) and let requests queue briefly for a connection. |
