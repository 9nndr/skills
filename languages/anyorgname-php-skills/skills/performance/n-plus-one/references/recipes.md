---
parent-skill: n-plus-one
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: N+1 Query Problem

## Recipe: Fix N Plus One

1. Reproduce the page with a query profiler or an `enableQueryLog`/query-logger
assertion and confirm the count scales with the number of parent rows.
   - Verify: Query count grows roughly linearly as you add parent rows, confirming an N+1.
2. Add eager loading for every relation (and nested path) the loop or view touches,
constraining columns and including join keys — e.g. `Post::with('author:id,name')`.
   - Verify: The relations resolve from the eager-loaded batch with no per-row query.
3. Re-run the profiler to confirm the count dropped to a small constant, then enable
lazy-loading prevention in tests so the N+1 cannot silently return.
   - Verify: Query count is now O(1) in parent rows and a regression test fails if lazy access reappears.
