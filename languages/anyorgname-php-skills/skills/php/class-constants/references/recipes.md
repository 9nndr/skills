---
parent-skill: class-constants
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Class Constants

## Recipe: Define Class Constant

1. Declare the constant with an explicit visibility, e.g. `private const MAX_TRIES = 3;`
(add a type on PHP 8.3, `private const int MAX_TRIES = 3;`).
   - Verify: `ReflectionClassConstant` reports the expected visibility
2. Reference the constant with `self::MAX_TRIES` for a fixed value, or `static::MAX_TRIES`
when subclasses should be able to override it.
   - Verify: A subclass override changes behavior only when `static::` is used
3. If the constant is one of a closed related set and the runtime is PHP 8.1+, migrate the
group to a backed enum instead of adding more constants.
   - Verify: A closed set is expressed as an enum; standalone values remain constants
