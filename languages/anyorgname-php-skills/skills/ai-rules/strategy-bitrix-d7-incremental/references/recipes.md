---
parent-skill: strategy-bitrix-d7-incremental
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-bitrix-d7-incremental/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Incremental Bitrix D7 Migration

## Recipe: Incremental D7

1. Choose a single entity to migrate, wrap its current legacy access in a small
interface, and route existing consumers through that seam without changing
behavior yet.
   - Verify: The chosen entity's consumers call the seam, and the portal still behaves exactly
as before over the legacy implementation.
2. Add a D7 ORM implementation behind the same seam, switch consumers to it one at a
time verifying after each, and remove the legacy implementation only once the last
consumer has moved.
   - Verify: Each consumer works on the D7 path after its cutover, the portal is verified at
every step, and legacy is removed only after the final consumer migrates.
