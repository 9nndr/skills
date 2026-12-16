---
parent-skill: value-objects
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Value Objects

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Anemic wrapper that just holds a scalar | A pass-through wrapper adds ceremony without the benefits, and callers still work with the raw scalar. | Give the value object real invariants and the behavior for its concept, or drop the<br>wrapper if the raw scalar is genuinely sufficient. |
| Mutable value object with setters | Mutation breaks the core guarantee — a value shared across the app can change under callers' feet. | Make properties `readonly` and model changes as `with*()` methods that return a new<br>instance. |
| Validating outside the value object | Callers forget to validate, so invalid instances slip in and the type stops guaranteeing anything. | Move all invariant checks into the constructor (or a named constructor) so an instance<br>cannot be created in an invalid state. |
