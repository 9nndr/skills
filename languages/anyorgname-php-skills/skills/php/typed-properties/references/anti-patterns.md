---
parent-skill: typed-properties
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Typed Properties

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Relying on docblock types on PHP 7.4+ | Docblock types are not enforced by the engine, so wrong assignments pass silently at runtime. | Add the native property type; keep `@var` only for shapes the type system cannot<br>express (e.g. `list<User>`). |
| Typing everything as mixed to silence the engine | A `mixed` property accepts anything, so it gives none of the safety that typing properties is meant to provide. | Declare the actual type; if absence is valid make it nullable, and initialize it<br>in the constructor. |
| Making a property nullable only to dodge initialization | A spurious nullable pushes null-checks onto every caller and hides the real<br>contract that the value is always present. | Keep the property non-nullable and initialize it in the constructor; reserve `?`<br>for genuinely optional values. |
