---
parent-skill: n-plus-one
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: N+1 Query Problem

## Notes

- **Eloquent lazy-load prevention landed in Laravel 8.43+ on PHP 7.4+** _(PHP >=7.4)_ — `Model::preventLazyLoading()` is available from Laravel 8.43 (PHP 7.4+); earlier
versions and other ORMs rely on a query logger or profiler assertion to catch
N+1. The eager-loading APIs (`with`, `load`, `withCount`) exist across supported
Laravel versions.
