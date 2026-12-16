---
parent-skill: value-objects
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Value Objects

## Compare by value with an equals method

Expose an `equals(self $other): bool` method that compares the meaningful fields, rather
than relying on `===` identity comparison.

**Why:** Two value objects with identical contents should be equal; `===` compares object
identity, so distinct instances of the same value would wrongly compare as different.

## Keep value objects small and behavior-rich

Scope each value object to one concept and give it the behavior that belongs to that
concept (formatting, arithmetic, comparison) instead of leaking logic to callers.

**Why:** A focused value object with its own methods removes duplicated primitive-handling code
and keeps domain rules in one place.

## Offer named constructors for clarity

Add static named constructors (e.g. `Money::fromCents(int $cents)`, `Email::fromString()`)
when there are multiple valid ways to build the value or the raw constructor is ambiguous.

**Why:** Named constructors document intent and let each entry point validate its own input,
keeping the primary constructor focused on the canonical form.

## Return a new instance instead of mutating

Model changes as `with*()` methods that return a new instance with the changed field,
never as setters that mutate the current object.

**Why:** Immutability means the object never changes; `with*()` keeps the original intact and
hands back a new valid value, which is safe to pass around and cache.
