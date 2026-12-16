---
parent-skill: transactions
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Database Transactions

## Recipe: Safe Transaction

1. Start the transaction, then `SELECT ... FOR UPDATE` the exact rows you will
change so concurrent writers block instead of racing.
   - Verify: A second connection's write to the same rows waits until this transaction commits.
2. Perform the DML, then commit. Wrap the block in try/catch so any exception
triggers a rollback and rethrow, leaving no open transaction behind.
   - Verify: On a thrown error the row values are unchanged and no locks remain held.
3. Enclose steps 1–2 in a retry loop that catches deadlock/lock-wait errors, rolls
back, backs off briefly, and retries up to a small fixed limit before failing.
   - Verify: A forced deadlock is retried and eventually succeeds, or fails cleanly after the retry budget.
