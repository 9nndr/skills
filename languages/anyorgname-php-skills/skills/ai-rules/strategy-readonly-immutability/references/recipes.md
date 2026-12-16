---
parent-skill: strategy-readonly-immutability
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-readonly-immutability/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Readonly and Immutability

## Recipe: Make Immutable

1. Declare the fields readonly, set them all in a constructor that enforces the
invariants, and copy any mutable inputs defensively.
   - Verify: Every field is readonly, the constructor rejects invalid input, and no mutable
input is stored by reference.
2. Replace any setter with a with-style method that returns a new instance carrying
the change, and return copies or immutable views of internal collections.
   - Verify: No setter mutates the object in place, each change returns a new instance, and no
method leaks a mutable reference to internal state.
