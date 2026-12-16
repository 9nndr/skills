---
parent-skill: custom-rules
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHPStan Custom Rules

## Deciding on names instead of resolved types

Comparing `$node->name->toString()` or the raw class name to a literal misses
subclasses, aliases, and interface implementers, causing both false negatives and
false positives.

**Why:** The AST name is the lexical token, not the resolved type; only `Scope` knows what a
variable or call actually resolves to after inheritance and use-aliases.

**Fix:** Resolve the type with `$scope->getType(...)` and compare with `ObjectType` /
`isSuperTypeOf()` so subtypes are handled correctly.

## RuleTestCase fails to construct rule dependencies

A RuleTestCase that news up the rule by hand breaks when the rule needs
PHPStan-provided services like `ReflectionProvider` or `RuleLevelHelper`.

**Why:** Those services come from PHPStan's container; instantiating them manually in the
test is fragile and diverges from how the rule runs in production.

**Fix:** Obtain container services in `getRule()` via helpers such as
`self::getContainer()->getByType(ReflectionProvider::class)` (or
`self::createReflectionProvider()`), matching the real wiring.

## getNodeType returns an abstract or parent node

Returning an abstract PhpParser class (or `Node::class`) from `getNodeType()` makes
the rule fire on far too many or too few nodes, so it either never matches or
matches everything.

**Why:** PHPStan dispatches nodes by exact type; PHP-Parser has concrete subclasses (e.g.
`MethodCall` vs `StaticCall`) and picking the wrong level of the hierarchy misses
the real nodes.

**Fix:** Return the concrete node class you actually inspect (e.g.
`PhpParser\Node\Expr\MethodCall::class`) and verify with a fixture that it fires.
