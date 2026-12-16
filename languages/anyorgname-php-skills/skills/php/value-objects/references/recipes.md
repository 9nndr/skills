---
parent-skill: value-objects
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Value Objects

## Recipe: Build Value Object

1. Declare the fields as promoted `readonly` constructor parameters, e.g.
`public function __construct(public readonly int $amountCents, public readonly string $currency) {}`.
   - Verify: The property cannot be reassigned after construction
2. In the constructor, check each invariant and throw `InvalidArgumentException` on
violation (e.g. reject a negative amount or an empty currency code).
   - Verify: Constructing with invalid data throws, never returns a bad instance
3. Add an `equals(self $other): bool` method comparing the fields, and `with*()` methods
that return new instances for any change.
   - Verify: Two objects with equal fields report equal; `with*()` leaves the original unchanged
