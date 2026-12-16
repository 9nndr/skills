---
parent-skill: strategy-preserve-public-api
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-preserve-public-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Preserve Public API

## Recipe: Preserve Contract

1. Determine which members are part of the public contract, then search the codebase
and known consumers to map who depends on them.
   - Verify: You know exactly which members are public and have a list of their callers or
consuming packages.
2. Implement the change additively — new method, optional parameter, or delegating
shim — and deprecate anything to be removed rather than deleting it now.
   - Verify: Every existing caller still compiles and behaves the same, and any member slated
for removal is deprecated with a documented replacement rather than deleted.
