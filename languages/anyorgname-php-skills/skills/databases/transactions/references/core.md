---
parent-skill: transactions
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Database Transactions

## Acquire locks in a consistent order across transactions

When a transaction touches several rows or tables, always lock them in the same
deterministic order (for example, ascending primary key) across all code paths.

**Why:** Deadlocks arise when two transactions grab the same locks in opposite orders; a
consistent order makes that cycle impossible.

## Match the isolation level to the anomaly you must prevent

Default to READ COMMITTED or REPEATABLE READ for OLTP; raise to SERIALIZABLE
only for invariants that must never see phantoms, and use `SELECT ... FOR UPDATE`
to lock specific rows instead of escalating isolation globally.

**Why:** Higher isolation prevents more anomalies but takes more locks and raises
deadlock and contention; row-level locking targets the exact rows at risk.

## Use savepoints for partial rollback of nested work

Wrap an optional sub-step in `SAVEPOINT sp; ... ROLLBACK TO sp;` so one failing
part rolls back without discarding the whole transaction. Frameworks emulate
nested transactions this way.

**Why:** A plain nested BEGIN does not create a real inner transaction; savepoints are
the only way to undo part of the work while keeping the outer transaction open.
