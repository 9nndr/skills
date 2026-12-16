---
parent-skill: openapi
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: OpenAPI 3 for PHP APIs

## Making breaking changes without a version bump

Renaming or removing a field, tightening a type, or changing a status code in
place breaks every existing client that relied on the old shape.

**Why:** Consumers cannot distinguish an intended breaking change from a bug; requests start failing in production.

**Fix:** Prefer additive changes (add fields, deprecate old ones); when a break is
unavoidable, ship a new major version path and run both until clients migrate.

## Documenting entities directly leaks internal fields

Generating schemas straight from ORM entities exposes internal columns, relations,
and soon-to-change shapes as if they were the public contract.

**Why:** Internal fields (password hashes, soft-delete flags, foreign keys) leak to every
consumer, and any refactor of the entity becomes a breaking API change.

**Fix:** Map responses to explicit DTOs or resource classes and generate the spec from
those, so the public shape is decoupled from persistence.

## Dangling or duplicated schema definitions

Inlining the same shape in many operations, or referencing a `$ref` to a component
that does not exist, produces a bloated or invalid spec that codegen rejects.

**Why:** Duplicated shapes drift independently, and a dangling $ref fails validation and client generation.

**Fix:** Define each shape once under `components.schemas` and `$ref` it everywhere; run a
spec linter that resolves all references before publishing.

## The committed spec silently drifts from the code

When the spec is generated or edited manually but never re-checked in CI, the code
evolves and the published contract quietly becomes wrong.

**Why:** Consumers trust the spec, so drift ships broken clients and undocumented behavior without any error.

**Fix:** Regenerate (code-first) or diff (contract-first) the spec on every build and fail
CI on any mismatch, plus validate responses against the spec in tests.
