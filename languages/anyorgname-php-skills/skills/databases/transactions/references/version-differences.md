---
parent-skill: transactions
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Database Transactions

## Notes

- **MySQL 8 adds atomic DDL, but DML still cannot span it** _(PHP >=7.4)_ — MySQL 8.0 makes individual DDL statements crash-safe (atomic DDL), but DDL still
causes an implicit commit of your open transaction; the InnoDB default
isolation level remains REPEATABLE READ across 5.7 and 8.0.
