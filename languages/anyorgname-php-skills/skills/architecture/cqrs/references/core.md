---
parent-skill: cqrs
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CQRS (Command Query Responsibility Segregation)

## Give each command and query one handler

Route each command or query message to exactly one handler dedicated to it, rather than a
service with many mixed methods.

**Why:** A one-message-one-handler mapping keeps each use case isolated and independently testable, and
makes the set of supported operations explicit.

## Shape read models around the view, not the domain

Build read models as flat, view-shaped DTOs that a query returns directly, rather than loading
the write-side aggregate and reshaping it in the controller.

**Why:** A purpose-built read model returns exactly what the screen needs in one step, avoiding the
overhead and awkward mapping of forcing the write model to serve reads.

## Start with one store before splitting databases

Separate the command and query models in code first while both read from the same database;
only introduce a separate read store when a measured need justifies it.

**Why:** The code-level split delivers most of CQRS's clarity with little risk, whereas separate stores
add synchronization and consistency complexity that many systems never need.
