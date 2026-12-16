---
parent-skill: eloquent-casting
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Eloquent Attribute Casting

## Notes

- **casts() method preferred from Laravel 11** — From Laravel 11 the recommended place for casts is a protected `casts()` method
returning an array; the `$casts` property still works for 10.x and back-compat.
