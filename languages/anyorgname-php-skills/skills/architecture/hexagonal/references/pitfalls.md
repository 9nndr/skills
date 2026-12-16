---
parent-skill: hexagonal
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Hexagonal Architecture (Ports & Adapters)

## Ports with an anemic core behind them

Wrapping getters and setters in ports while the real logic lives in adapters produces the
ceremony of hexagonal with none of its benefit.

**Why:** If the core holds only data and the behavior sits in controllers or repositories, the
hexagon protects nothing and the extra interfaces just add layers.

**Fix:** Put the actual business rules in the domain core so the ports guard meaningful behavior,
not a pass-through data holder.

## Leaking infrastructure types through a port

Declaring a port method that returns or accepts a framework type (an Eloquent model, a
PSR request) drags infrastructure back into the core.

**Why:** If the interface itself mentions an ORM or transport class, the domain now compiles
against infrastructure and the isolation the port promised is gone.

**Fix:** Type ports only in domain terms — entities, value objects, and DTOs the core owns — and
map to and from framework types inside the adapter.

## Sharing one persistence model as the domain model

Reusing the ORM entity as the domain entity ties the core's shape to the database schema
and its lazy-loading behavior.

**Why:** Persistence models carry mapping annotations, relations, and framework lifecycle hooks; letting
the domain depend on them re-couples the core to the database.

**Fix:** Keep a plain domain model and translate it to and from the persistence model inside the
driven adapter, even when the two look similar today.
