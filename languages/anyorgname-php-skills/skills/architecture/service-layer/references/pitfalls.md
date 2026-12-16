---
parent-skill: service-layer
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Service Layer (Application Services)

## The service swelling into a transaction script

Letting all the business rules pile up inside the service method produces a long procedural
transaction script with an anemic domain underneath.

**Why:** When rules live in the service instead of the aggregates, the domain becomes a bag of getters
and the service grows unmaintainable and hard to reuse.

**Fix:** Move each rule onto the entity or value object it belongs to, leaving the service to load,
invoke behavior, and save.

## Framework request objects leaking into the service

Passing the raw HTTP request or session into the application service ties the use case to the
web delivery mechanism.

**Why:** A service that reads the request cannot be driven from a CLI command or queue worker, and its
tests must fabricate framework objects.

**Fix:** Have the controller extract the needed values into a plain input DTO and pass that to the
service, keeping the service delivery-agnostic.

## Nested services with tangled transactions

Having one application service call another, each opening its own transaction, produces nested
or overlapping transaction scopes that are hard to reason about.

**Why:** Nested transactions can commit partially or deadlock, and it becomes unclear which service owns
the atomic boundary of the overall operation.

**Fix:** Keep one transaction boundary per top-level use case; extract shared steps into domain services
or plain collaborators that do not open their own transaction.
