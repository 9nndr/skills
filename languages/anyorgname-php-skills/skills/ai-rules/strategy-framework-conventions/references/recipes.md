---
parent-skill: strategy-framework-conventions
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-framework-conventions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Follow Framework Conventions

## Recipe: Follow Conventions

1. Identify the framework's conventional directory for the artifact and open an
existing peer of the same kind to copy its shape.
   - Verify: You have named the target directory and an existing example file the new code
will mirror.
2. Use the framework's generator when one exists, otherwise write the file in the
conventional location with the conventional base class and wire it through the
container and config layer.
   - Verify: The new file sits in the standard path, extends the standard base, and resolves
its dependencies through the container rather than by hand.
