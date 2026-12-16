---
parent-skill: transactions
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Database Transactions

## DDL inside a transaction triggers an implicit commit

Running a `CREATE TABLE`, `ALTER TABLE`, or `TRUNCATE` inside what looks like a
transaction silently commits everything before it, so a later ROLLBACK cannot
undo the earlier writes.

**Why:** MySQL issues an implicit commit before and after most DDL, breaking the atomic boundary you expected.

**Fix:** Keep schema changes out of data transactions; run migrations separately, and
never mix DDL with the DML you intend to roll back.

## External calls inside a transaction hold locks for seconds

Making an HTTP request, calling a payment API, or dispatching a job while a
transaction is open keeps its row locks held for the entire network round-trip.

**Why:** Locks live until commit, so slow I/O inside the transaction serializes other writers and multiplies deadlocks.

**Fix:** Do the DB writes and commit first, then perform external work; if the external
result must persist, use an outbox row committed in the same transaction and
processed afterward.

## A second BEGIN silently commits the first transaction

Issuing `START TRANSACTION` while one is already open commits the outer
transaction instead of nesting, so the two blocks are not atomic together.

**Why:** MySQL has no real nested transactions; a new BEGIN implicitly commits the current one.

**Fix:** Use SAVEPOINT for inner units of work, or rely on a framework's transaction
helper that tracks depth and emits savepoints instead of raw BEGIN.

## Catching a deadlock and continuing corrupts state

Catching a deadlock exception and proceeding as if the write succeeded leaves
the transaction already rolled back by the engine, so later statements run
outside any transaction.

**Why:** InnoDB rolls back the victim transaction entirely on deadlock; ignoring the
error means half the intended work never happened.

**Fix:** On a deadlock, roll back explicitly, then retry the whole unit of work from the
start with backoff, or fail loudly after the retry budget.
