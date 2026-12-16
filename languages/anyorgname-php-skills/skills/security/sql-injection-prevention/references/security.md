---
parent-skill: sql-injection-prevention
purpose: security
layer: 1
load-when: Agent handles I/O, auth, or untrusted input
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Security: SQL Injection Prevention

## Stored procedures are safe only when they parameterize

Call stored procedures with bound parameters, and inside the procedure avoid
dynamic SQL built by concatenation; if dynamic SQL is required, bind through the
driver's prepared-statement mechanism.

**Why:** A stored procedure that concatenates its arguments into an `EXEC`/`PREPARE` string
is just as injectable as inline SQL, so procedures are not automatically safe.
