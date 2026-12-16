---
parent-skill: sql-injection-prevention
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: SQL Injection Prevention

## Trying to bind a table or column name

Binding a placeholder for an identifier (e.g. `ORDER BY ?` with a column name)
either errors or quotes the name as a string literal, so the query silently sorts
by a constant.

**Why:** Placeholders are for values only; developers assume they cover identifiers and then
fall back to interpolation, re-introducing injection.

**Fix:** Resolve the identifier through an allow-list array and interpolate only the
matched, known-safe name.

## Passing an array to a single IN placeholder

Writing `WHERE id IN (?)` and binding an array does not expand — PDO binds the
array as one scalar (often stringified), so the match is wrong.

**Why:** Developers expect the driver to expand arrays; it does not, and a common
workaround is to `implode()` the raw ids, which is injectable.

**Fix:** Build `count($ids)` placeholders dynamically and bind each id, or use a
query-builder `whereIn()` that generates the placeholders for you.

## Interpolating input into whereRaw or DQL

Using an ORM does not make input safe if you interpolate it into a raw fragment,
e.g. `->whereRaw("name = '$name'")` or a concatenated DQL string.

**Why:** Teams assume the ORM sanitizes everything, so raw-expression injections slip
through code review as "we use Eloquent/Doctrine, we are safe".

**Fix:** Pass bindings to the raw method (`whereRaw('name = ?', [$name])`) or use
`setParameter()` in DQL so the value is bound, not interpolated.
