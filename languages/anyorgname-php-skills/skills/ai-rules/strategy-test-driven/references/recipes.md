---
parent-skill: strategy-test-driven
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-test-driven/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Test-Driven Changes

## Recipe: Red Green

1. Write or extend a test that captures the desired behavior, then run it and
confirm it fails for the intended reason.
   - Verify: The new test runs and fails with a message that clearly reflects the missing
behavior, not a setup error.
2. Implement the smallest change that makes the new test pass, then run the full
relevant suite and confirm every test is green before finishing.
   - Verify: The new test passes and the whole suite is green, with no test skipped or
weakened to get there.
