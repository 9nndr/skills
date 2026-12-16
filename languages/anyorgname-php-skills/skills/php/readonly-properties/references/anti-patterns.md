---
parent-skill: readonly-properties
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Readonly Properties

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing mutable state behind a readonly property | The object appears immutable but its observable state still mutates, breaking the guarantee callers rely on. | Hold only immutable values (scalars, other readonly/value objects) inside readonly<br>properties, or defensively copy on the way in. |
| Marking mutable entities readonly | Readonly then forces awkward full-object reconstruction on every state change, fighting the entity's nature. | Reserve readonly for value objects and DTOs; keep mutable entities as ordinary<br>typed properties with controlled mutators. |
| Adding a setter to a readonly property | The write from the setter still throws `Cannot modify readonly property`, and the setter misrepresents the contract. | Remove the setter; expose a `withX()` method that returns a new instance for<br>derived state. |
