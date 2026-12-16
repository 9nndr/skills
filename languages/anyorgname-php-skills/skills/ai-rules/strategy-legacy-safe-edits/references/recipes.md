---
parent-skill: strategy-legacy-safe-edits
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-legacy-safe-edits/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Legacy-Safe Edits

## Recipe: Legacy Safe Edit

1. Identify the single legacy file and lines to change and confirm the runtime
version so you use only constructs it supports.
   - Verify: The change is scoped to one legacy component and uses only syntax valid on that
runtime.
2. Make the smallest edit in the legacy style, leaving surrounding legacy untouched,
so the change is a single reversible patch.
   - Verify: The diff touches only the required lines and can be reverted as one patch.
