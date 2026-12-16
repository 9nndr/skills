---
parent-skill: autowiring
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Autowiring

## Define an autowiring alias for each interface

For every interface used as a type-hint, ensure exactly one autowiring alias maps
it to the chosen implementation; when several implementations exist, alias the
default and use `#[Autowire(service: ...)]` for the exceptions.

**Why:** Autowiring needs a single implementation per type; the alias names it, and the
attribute overrides the alias where a different implementation is required.

## Use

When one argument needs a specific service, an env value, or a parameter that
type alone cannot resolve, annotate just that parameter with `#[Autowire(...)]`
rather than writing a full service definition.

**Why:** The attribute overrides autowiring locally and keeps the rest of the constructor
type-resolved, so configuration stays minimal and colocated with the code.

## Diagnose failures with debug:autowiring

When autowiring cannot resolve a type, run `php bin/console debug:autowiring
<Type>` to see which service or alias (if any) satisfies it, then add the missing
alias, bind, or `#[Autowire]` accordingly.

**Why:** `debug:autowiring` shows exactly which types are autowirable, turning a cryptic
compile error into a concrete missing-alias or ambiguity to fix.

## Disambiguate with named-argument binding

When two services share a type or an argument is a scalar, bind by the argument
name — `bind: { $primaryMailer: '@app.mailer.primary' }` — so autowiring picks
the right value for that parameter name across services.

**Why:** Named binding resolves ambiguity by parameter name without a full definition,
letting the rest of the class stay autowired.
