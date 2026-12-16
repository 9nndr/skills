---
parent-skill: readonly-properties
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Readonly Properties

## Recipe: Build Value Object

1. Declare the class and give it a promoted, typed readonly constructor, e.g.
`public function __construct(public readonly int $amount, public readonly string $currency)`.
   - Verify: Constructing the object sets both properties and typing is enforced
2. Add a `withAmount(int $amount): self` method that returns
`new self($amount, $this->currency)` instead of mutating the current object.
   - Verify: Calling withAmount() returns a new object and leaves the original unchanged
3. Assert that writing to a property from outside throws, e.g.
`$money->amount = 5;` raises `Error: Cannot modify readonly property`.
   - Verify: The external write throws an Error rather than mutating the object
