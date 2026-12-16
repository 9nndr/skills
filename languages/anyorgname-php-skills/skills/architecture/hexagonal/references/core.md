---
parent-skill: hexagonal
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Hexagonal Architecture (Ports & Adapters)

## Separate driving ports from driven ports

Split ports into driving (inbound, called by controllers and CLI to invoke the core) and
driven (outbound, implemented by persistence and clients the core calls).

**Why:** Naming the two sides clarifies who calls whom, so the inbound API of the core and its
outbound needs stay distinct and easy to reason about.

## Keep the domain free of framework types

Keep framework, ORM, and transport types (requests, Eloquent models, HTTP clients) out of
the domain; translate them to plain domain objects in the adapter.

**Why:** A domain that never imports infrastructure can be tested with no bootstrapping and reused
across delivery mechanisms without change.

## Wire ports to adapters only at the composition root

Bind each port to a concrete adapter in one composition root (the container config or
bootstrap), never by having the core reach for a concrete class.

**Why:** Centralized wiring keeps construction out of the domain, so the choice of adapter is a
configuration decision the core is unaware of.
