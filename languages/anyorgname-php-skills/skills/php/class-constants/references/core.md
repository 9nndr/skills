---
parent-skill: class-constants
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Class Constants

## Mark constants final to block override

Declare `final const` (PHP 8.1+) when a subclass must not redefine the value, so the
constant is guaranteed stable across the hierarchy.

**Why:** Child classes can otherwise override an inherited constant; `final` locks the value
and documents that intent to readers and static analysis.

## Publish shared contracts as interface constants

Put constants that several implementers must share on an interface; implementing
classes inherit them and cannot weaken the contract.

**Why:** Interface constants are always public and inherited, giving one authoritative source
of shared fixed values without a base-class dependency.

## Use late static binding for constants meant to be overridden

Reference a constant with `self::NAME` to always resolve the defining class, and
`static::NAME` when a subclass should be able to override the value (late static binding).

**Why:** `self::` binds at compile time to the current class; `static::` resolves at runtime to
the called class, so the choice decides whether overrides take effect.

## Add a type to constants on PHP 8.3

On PHP 8.3+, give constants an explicit type (`public const string ROLE = 'admin';`)
so overrides in subclasses and interfaces must keep a compatible type.

**Why:** Typed constants let the engine and static analysis reject an incompatible override,
tightening contracts that were previously untyped.
