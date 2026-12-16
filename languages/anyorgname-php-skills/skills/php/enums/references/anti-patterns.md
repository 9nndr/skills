---
parent-skill: enums
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Enums

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Class constants where an enum fits | Class constants give no type safety — any string is accepted, and IDEs cannot enforce the set. | Use a backed enum so the type system rejects invalid values at the boundary. |
| Passing scalar around instead of the enum | Downgrading to a scalar discards type safety, re-introducing the stringly-typed bugs enums remove. | Keep the enum type across the domain; convert to `->value` only at the persistence or serialization edge. |
| Comparing enum to raw string | An enum instance is never identical to a scalar, so the comparison is always false and the bug is silent. | Compare enum-to-enum (`$status === Status::Paid`) or compare `$status->value === 'paid'` when a scalar is unavoidable. |
