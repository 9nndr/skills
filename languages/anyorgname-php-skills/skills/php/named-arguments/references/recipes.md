---
parent-skill: named-arguments
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Named Arguments

## Recipe: Clarify A Call

1. Find the call's bare booleans, nulls, and same-typed literals that a reader cannot
interpret without opening the function signature.
   - Verify: You can point to at least one argument whose meaning is not obvious from the value
2. Prefix each unclear argument with its parameter name from the signature, keeping any
leading positional arguments in place before the named ones.
   - Verify: Every flag and same-typed literal now reads as `name: value`
3. Remove any default-valued arguments you only passed to reach a later one, then run the
test suite to confirm the defaults still produce the same behavior.
   - Verify: The call is shorter, self-documenting, and the tests still pass
