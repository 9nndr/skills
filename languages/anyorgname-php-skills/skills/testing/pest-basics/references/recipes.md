---
parent-skill: pest-basics
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Pest PHP Testing Basics

## Recipe: Write First Pest Test

1. Add Pest with `composer require pestphp/pest --dev` and run `./vendor/bin/pest --init`.
   - Verify: `./vendor/bin/pest` runs and reports 0 tests without error
2. In `tests/Feature`, add `it('adds numbers', function () { expect(add(1, 2))->toBe(3); });`.
   - Verify: `./vendor/bin/pest` shows the test passing
3. Replace duplicated cases by appending `->with([[1, 2, 3], [2, 2, 4]])` and reading
the row values as closure parameters.
   - Verify: The runner reports one passing test per dataset row
