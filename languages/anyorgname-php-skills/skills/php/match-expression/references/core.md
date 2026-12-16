---
parent-skill: match-expression
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP match Expression

## Group multiple subjects into one arm

List several comma-separated values on a single arm (`1, 3, 5 => 'odd'`) when they
share a result, instead of duplicating the arm body.

**Why:** Comma-separated conditions replace `switch` fall-through cleanly and keep each
distinct outcome to exactly one arm, so intent stays obvious.

## Use match(true) for range and predicate branching

Use `match (true)` with boolean conditions in each arm when branching on ranges
or predicates (`$score >= 90 => 'A'`) rather than a single equality subject.

**Why:** `match (true)` evaluates each arm's expression for strict identity to `true`, giving
a clean expression form for the if/elseif ladders that plain `match` cannot express.
