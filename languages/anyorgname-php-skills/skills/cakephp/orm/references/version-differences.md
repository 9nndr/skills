---
parent-skill: orm
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: CakePHP ORM

## Notes

- **CakePHP 5 splits SelectQuery and tightens types** — CakePHP 5 introduces dedicated `SelectQuery`/`InsertQuery`/`UpdateQuery`/`DeleteQuery`
classes and requires PHP 8.1+, so type against those interfaces rather than the single
CakePHP 4 `Query` class.
