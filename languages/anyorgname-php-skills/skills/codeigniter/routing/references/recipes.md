---
parent-skill: routing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CodeIgniter 4 Routing

## Recipe: Protected Group

1. Add the filter to `Config\Filters::$aliases`, e.g. `'auth' => \App\Filters\AuthFilter::class`,
so routes can reference it by name.
   - Verify: The alias resolves without a "filter not found" error
2. Wrap the admin routes in `$routes->group('admin', ['filter' => 'auth'], function ($r) { ... })`
so every route in the group runs the filter.
   - Verify: An unauthenticated request to any admin route is rejected by the filter
3. Inside the group, declare `$r->get('users/(:num)', 'Users::show/$1')` and
`$r->post('users', 'Users::create')` and name them with the `as` option.
   - Verify: A GET to a numeric id reaches Users::show and route_to() builds the URL
