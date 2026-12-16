---
parent-skill: laravel
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — Laravel Smells

## Notes

- **preventLazyLoading available from Laravel 8** _(PHP >=7.4)_ — `Model::preventLazyLoading()` for surfacing N+1 in non-production has been available since
Laravel 8 and works across the 9.x–12.x range this audit targets; on older apps rely on
the query log or Telescope instead.
