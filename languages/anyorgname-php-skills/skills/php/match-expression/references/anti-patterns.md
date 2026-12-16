---
parent-skill: match-expression
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP match Expression

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Catch-all default over an enum | A default silently absorbs newly added enum cases, hiding the exact place that now needs updating. | Drop the default and let static analysis (PHPStan level 8) flag the non-exhaustive match at build time. |
| Nested ternaries where match fits | Nested ternaries are hard to read, error-prone with precedence, and were deprecated without parentheses. | Express the branching as a `match` where each condition and result is on its own arm. |
| Value-returning switch on PHP 8+ | Such a switch relies on loose comparison, needs manual `break`s, and repeats the<br>assignment target — all bugs and boilerplate that match removes. | Replace it with a single `match` expression assigned or returned directly. |
