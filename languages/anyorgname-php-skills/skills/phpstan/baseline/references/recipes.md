---
parent-skill: baseline
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHPStan Baseline

## Recipe: Adopt Baseline

1. Set the target `level` in `phpstan.neon`, then run
`vendor/bin/phpstan analyse --generate-baseline` to snapshot current errors.
   - Verify: A `phpstan-baseline.neon` file is written listing the existing errors.
2. Add `includes: [phpstan-baseline.neon]` to `phpstan.neon`, then commit both files
so the frozen errors apply everywhere.
   - Verify: A fresh `vendor/bin/phpstan analyse` now exits 0.
3. Run plain `phpstan analyse` in CI so new errors fail; as you touch legacy files,
fix their baselined errors and regenerate so the baseline only shrinks.
   - Verify: CI fails on a newly introduced error and the baseline count trends downward.
