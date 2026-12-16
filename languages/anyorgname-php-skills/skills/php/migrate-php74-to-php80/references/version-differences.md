---
parent-skill: migrate-php74-to-php80
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/migrate-php74-to-php80/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Migrate PHP 7.4 to PHP 8.0

## Notes

- **Native attributes replace annotation docblocks** _(PHP >=8.0)_ — PHP 8.0 adds native attributes with the `#[Attribute]` syntax, a first-class replacement
for docblock annotations parsed by libraries on 7.4.
- **Constructor property promotion added** _(PHP >=8.0)_ — PHP 8.0 lets you declare and assign properties directly in the constructor signature
with a visibility modifier, collapsing the boilerplate 7.4 required.
- **Magic method signatures enforced** _(PHP >=8.0)_ — PHP 8.0 enforces the declared signatures of magic methods such as `__toString`, `__get`,
and `__call`, rejecting mismatched parameter or return types that 7.4 tolerated.
- **match expression added; match becomes reserved** _(PHP >=8.0)_ — PHP 8.0 adds the `match` expression (strict comparison, returns a value) and makes
`match` a reserved keyword, so any identifier named `match` must be renamed.
- **Named arguments added** _(PHP >=8.0)_ — PHP 8.0 adds named arguments, letting callers pass `func(limit: 10)` and skip optional
parameters — but it makes parameter names part of the callable's public contract.
- **Nullsafe operator ?-> added** _(PHP >=8.0)_ — PHP 8.0 adds the nullsafe operator `?->`, which short-circuits to `null` when the left
operand is null instead of erroring on a method call on null.
- **Functions removed in PHP 8.0** _(PHP >=8.0)_ — PHP 8.0 removes functions deprecated earlier, including `each()`, `create_function()`,
`money_format()`, and the `gmp_random()` alias — calls to them fatal-error.
- **Saner numeric-string comparison semantics** _(PHP >=8.0)_ — PHP 8.0 changes number-to-non-numeric-string comparison: the number is cast to string
rather than the string to `0`, so `0 == 'foo'` is now false where it was true on 7.4.
- **throw is now an expression** _(PHP >=8.0)_ — In PHP 8.0 `throw` is an expression, so it can be used in arrow functions, the null
coalescing operator, and ternaries — for example `$x = $v ?? throw new E();`.
- **Native union types added** _(PHP >=8.0)_ — PHP 8.0 supports native union types such as `int|string` in parameter, return, and
property declarations, replacing 7.4 phpdoc `@param int|string` hints.
- **Many warnings promoted to errors** _(PHP >=8.0)_ — PHP 8.0 promotes several former warnings and notices to `Error` or `TypeError` — for
example undefined array keys warn, while some invalid operations now throw.
