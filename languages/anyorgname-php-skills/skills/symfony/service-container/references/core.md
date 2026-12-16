---
parent-skill: service-container
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Service Container Basics

## Alias an interface to a concrete implementation

When code depends on an interface, add an alias mapping the interface id to the
chosen concrete service id so type-hints on that interface resolve to one
implementation.

**Why:** An alias tells the container which implementation satisfies an interface, letting
consumers depend on the abstraction while the container supplies the concrete class.

## Bind scalar arguments under _defaults

Supply values the container cannot infer — scalars, env references, or specific
services — with a `_defaults.bind` entry keyed by `$argumentName` or by type,
rather than writing a full per-service definition.

**Why:** Binds keep configuration DRY: one entry feeds the same argument name across every
service, while autowiring still resolves the rest by type.

## Autoload services with a resource glob

Register application services in bulk with a single `App\:` `resource:` glob and
an `exclude:` list, instead of declaring each class individually in services.yaml.

**Why:** Resource-based autoloading registers every class as a private, autowired service
automatically, so new classes need no manual configuration.

## Know what tags do, defer deep use to DI

Recognize that a service tag labels a service for a subsystem (e.g.
`kernel.event_listener`, `twig.extension`) and that autoconfigure applies common
tags automatically; for collecting or prioritizing tagged services, use the
dependency-injection skill.

**Why:** Tags are a container fundamental worth recognizing, but the mechanics of
gathering and ordering tagged services are advanced DI concerns.
