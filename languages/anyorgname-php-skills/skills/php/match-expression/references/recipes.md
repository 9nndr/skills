---
parent-skill: match-expression
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP match Expression

## Recipe: Refactor Switch To Match

1. Confirm each `case` in the `switch` only computes one value and assigns it to the
same variable (or returns it); note that shared value across cases.
   - Verify: Every case ends by assigning the same target or returning
2. Turn each `case X:` into an arm `X =>`, group cases that share a result with commas,
and assign the whole `match` to the target variable.
   - Verify: The `switch`, `break`, and repeated assignment are gone; one `match` remains
3. Drop the `default` when the subject is a closed set you want to keep exhaustive;
keep an explicit `default` only when the input is genuinely open-ended.
   - Verify: A new enum case triggers a static-analysis or UnhandledMatchError signal, not silent fallthrough
