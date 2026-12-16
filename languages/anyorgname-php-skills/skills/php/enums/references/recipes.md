---
parent-skill: enums
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Enums

## Recipe: Define Backed Enum

1. Declare `enum OrderStatus: string` and list each case with its stored scalar value.
   - Verify: `OrderStatus::Paid->value === 'paid'`
2. Add a `label(): string` method using `match ($this)` to map each case to display text.
   - Verify: `OrderStatus::Paid->label()` returns the expected string
3. At the controller boundary, resolve input with `OrderStatus::tryFrom($input)` and return 422 on null.
   - Verify: Invalid input yields a 422 response, not a 500
