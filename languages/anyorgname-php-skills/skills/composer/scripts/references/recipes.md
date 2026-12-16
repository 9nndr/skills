---
parent-skill: scripts
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/composer/scripts/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Composer Scripts

## Recipe: Build Check Pipeline

1. Add one script per tool under `scripts`, e.g. `"lint"`, `"analyse"`, and `"test"`,
each pointing at its binary in `vendor/bin`.
   - Verify: `composer test` runs the test suite on its own
2. Add a `"check"` script whose array calls `@lint`, `@analyse`, and `@test` in order so
one command runs the whole gate.
   - Verify: `composer check` runs lint, analyse, and test in sequence and stops on the first failure
3. Call `composer check` as the single quality step in the CI workflow.
   - Verify: The CI job runs `composer check` and fails the build if any sub-step exits non-zero
