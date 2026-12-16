---
parent-skill: versioning
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: API Versioning

## Making a breaking change inside the current version

Removing a field, renaming it, or tightening validation within v1 breaks live clients immediately.

**Why:** Existing consumers still expect the old contract, so an in-place breaking change fails their next request with no warning.

**Fix:** Ship the breaking change under a new major version, keep the old one running, and migrate clients before sunsetting it.

## Adding a new enum value silently breaks strict clients

Introducing a new value into a response enum (a new status) can break clients that exhaustively switch on the known set.

**Why:** Additive to the schema, but strict clients treat the unexpected value as invalid, so it behaves like a breaking change for them.

**Fix:** Document that enums may grow, tell clients to handle unknown values gracefully, and treat enum expansion as a signaled compatibility risk.

## Removing an old version without a sunset window

Deleting v1 the moment v2 ships, with no deprecation period, strands clients that have not migrated.

**Why:** Clients need time and signals to migrate; an abrupt removal turns a planned change into an outage for them.

**Fix:** Announce deprecation, emit Deprecation/Sunset headers, and run both versions through the sunset window before removing the old one.
