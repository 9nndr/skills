---
parent-skill: routing
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laravel Routing

## Notes

- **The api routes file is opt-in from Laravel 11** — In Laravel 11 and 12 the `routes/api.php` file and the api middleware group are
installed on demand with `php artisan install:api`, whereas 10.x ships them by
default.
- **Automatic scoped bindings from Laravel 9** — From Laravel 9, nested resources declared with a scoped child param automatically
scope the binding, and `->scopeBindings()` is available on routes and groups
across the 10.x–12.x range.
