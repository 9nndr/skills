---
parent-skill: eloquent-relationships
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Eloquent Relationships

## Notes

- **Relationship method return types tightened in Laravel 11+** — From Laravel 11, relationship methods carry generic return-type hints
(e.g. `HasMany<Post>`), improving static analysis and IDE completion.
- **preventLazyLoading available from Laravel 8.43** — `Model::preventLazyLoading()` and strict-loading exceptions are available from
Laravel 8.43+, so every supported 10.x–12.x release includes them.
- **Laravel 13 prevents lazy loading by default outside production** — Laravel 13 enables `Model::preventLazyLoading()` in non-production by
default; eager-load relationships to avoid `LazyLoadingViolationException`.
