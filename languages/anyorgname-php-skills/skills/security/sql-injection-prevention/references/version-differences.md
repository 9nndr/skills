---
parent-skill: sql-injection-prevention
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: SQL Injection Prevention

## Notes

- **Legacy mysql_* API removed in PHP 7** _(PHP >=7.4)_ — The old `mysql_*` functions were removed in PHP 7; use PDO or mysqli with prepared
statements, which have been available since PHP 5.1 (PDO) and 5.0 (mysqli).
- **PDO emulated prepares default persists across 7.4 to 8.4** _(PHP >=7.4)_ — From PHP 7.4 through 8.4, `PDO::ATTR_EMULATE_PREPARES` still defaults to true, so
explicitly disable it for server-side binding on every connection.
