---
parent-skill: typed-properties
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Typed Properties

## Recipe: Add Typed Property

1. Add the native type to the property declaration, e.g.
`private string $name;` or `private ?DateTimeImmutable $deletedAt;`.
   - Verify: Assigning a wrong-typed value now raises a `TypeError`
2. Assign every non-nullable typed property in the constructor, or promote it with
`public function __construct(private string $name)`.
   - Verify: A freshly-constructed object can read the property without an `Error`
3. For any property that may stay uninitialized, gate reads with
`isset($this->prop)` and return a safe fallback.
   - Verify: Reading before assignment returns the fallback, never a fatal `Error`
