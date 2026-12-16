---
parent-skill: class-constants
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Class Constants

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| A bag of constants where an enum belongs | Constants accept any scalar, so nothing stops an invalid value from flowing through the code. | Replace the group with a backed enum so the type system rejects values outside the set;<br>keep constants only for standalone or extensible values. |
| Inline magic numbers instead of a named constant | Duplicated literals drift apart and hide meaning, so a change means hunting every copy. | Name the value once as a class constant (`const MAX_TRIES = 3;`) and reference it,<br>keeping a single source of truth. |
| Leaving every constant public | Public constants become part of the API; callers depend on them and you can no longer change them freely. | Mark implementation detail constants `private const` or `protected const` (PHP 7.1+)<br>and expose only what is truly part of the contract. |
