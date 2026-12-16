---
parent-skill: query-builder
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/query-builder/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CodeIgniter 4 Query Builder

## Recipe: Filtered Read

1. Get a fresh builder with `$builder = $db->table('users')` and project columns
via `$builder->select('id, email, role')`.
   - Verify: The compiled SQL names only the requested columns
2. Filter with `$builder->where('role', $role)` passing the untrusted value as an
argument so the builder binds and escapes it.
   - Verify: The value appears as a bound parameter, not inlined text
3. Run `$rows = $builder->limit(50)->get()->getResultArray()` and handle the empty
case before using the rows.
   - Verify: An unmatched filter returns an empty array, not an error
