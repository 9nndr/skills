---
parent-skill: strategy-explicit-over-magic
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-explicit-over-magic/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Explicit Over Magic

## Recipe: De Magic

1. Identify each magic mechanism in the code — dynamic properties, __call, globals,
side-effectful accessors — and note the concrete members or dependencies it
stands in for.
   - Verify: You have a list of each magic point and the explicit property, method, or
parameter it should become.
2. Replace each magic point with a declared property, a named method, or an injected
dependency, and confirm behavior is unchanged with the existing tests.
   - Verify: No dynamic property, __call route, or global read remains where an explicit
member now exists, and the tests still pass.
