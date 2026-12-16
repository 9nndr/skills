---
parent-skill: migrations
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/migrations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Yii2 Database Migrations

## Notes

- **safeUp transactions depend on the database engine** _(PHP >=7.4)_ — safeUp/safeDown wrap changes in a transaction only where the database supports transactional DDL; MySQL/MariaDB auto-commit most DDL, so a failed multi-statement migration there may not fully roll back.
