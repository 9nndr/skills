---
parent-skill: sql-injection-prevention
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: SQL Injection Prevention

## Generate one placeholder per IN-list element

For an `IN (...)` clause built from an array, generate one placeholder per element
(e.g. `implode(',', array_fill(0, count($ids), '?'))`) and bind each value; do not
join the values into a single string.

**Why:** A single placeholder cannot expand to a list, and joining raw values into the
clause re-opens injection — one placeholder per bound value keeps the whole list
parameterized.

## Run application queries under a least-privilege DB user

Connect the application with a database account that has only the privileges it
needs (typically `SELECT`, `INSERT`, `UPDATE`, `DELETE` on its own schema) and no
`DROP`, `GRANT`, or file privileges.

**Why:** Least privilege is defense in depth — if any injection defense fails, a scoped
account limits the blast radius so an attacker cannot drop tables or read the
whole server.

## Bind LIKE patterns and escape wildcard metacharacters

Pass a LIKE search term as a bound parameter and, when the input must be a literal
substring, escape the `%` and `_` wildcards (with an `ESCAPE` clause) before
binding.

**Why:** Binding stops injection, but unescaped `%`/`_` from user input still change the
match semantics and can force costly full scans, so escape them when a literal
match is intended.
