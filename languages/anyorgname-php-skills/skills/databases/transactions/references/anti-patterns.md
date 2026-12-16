---
parent-skill: transactions
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Database Transactions

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Read-modify-write without locking loses updates | The gap between read and write is a race window; without a lock the last writer silently wins and updates are lost. | Use an atomic `UPDATE ... SET balance = balance + ?`, or `SELECT ... FOR UPDATE`<br>inside the transaction to lock the row before modifying it. |
| SERIALIZABLE on every query as a blanket safety net | The strictest isolation serializes access and cripples throughput when most queries never needed it. | Keep a sensible default (READ COMMITTED / REPEATABLE READ) and reach for<br>row-level `FOR UPDATE` locks or SERIALIZABLE only on the specific invariant-critical path. |
| One giant transaction wrapping a whole batch loop | A huge transaction bloats the undo log, holds locks for minutes, and makes retries all-or-nothing. | Commit in bounded chunks (e.g. every 1k rows) so locks release, undo stays<br>small, and a failure only costs the current chunk. |
