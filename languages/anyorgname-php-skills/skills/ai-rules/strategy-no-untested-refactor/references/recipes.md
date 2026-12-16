---
parent-skill: strategy-no-untested-refactor
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-no-untested-refactor/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — No Untested Refactor

## Recipe: Safe Refactor

1. Write tests that assert the current behavior of the target code and run them
until they pass against the unchanged code.
   - Verify: The new characterization tests pass against the original, un-refactored code.
2. Make small behavior-preserving edits and re-run the same tests after each edit,
stopping and reverting if any test changes.
   - Verify: The identical characterization tests are still green after the refactor.
