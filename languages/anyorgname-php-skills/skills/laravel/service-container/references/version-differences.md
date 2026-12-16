---
parent-skill: service-container
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laravel Service Container

## Notes

- **scoped() bindings available from Laravel 9** — `$app->scoped()` registers a binding resolved once per request/job lifecycle and
reset between them; it is available from Laravel 9 and useful under Octane.
