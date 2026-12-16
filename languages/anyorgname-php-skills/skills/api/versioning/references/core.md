---
parent-skill: versioning
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: API Versioning

## Classify changes as breaking or additive before shipping

Treat as breaking: removing or renaming a field, tightening validation, changing
a type or status code, or altering default behavior. Treat as additive: adding an
optional request field, a new response field, or a new endpoint. Only breaking
changes get a new major version.

**Why:** A clear rule for what breaks clients prevents both over-versioning (fragmenting
the API) and under-versioning (silently breaking consumers).

## Signal deprecation with standard headers and a sunset date

When retiring a version, return the `Deprecation` header and a `Sunset` header
with the removal date on responses from the old version, document the migration
path, and keep the old version running through the announced window.

**Why:** Machine-readable deprecation and sunset signals let client tooling warn and plan,
so consumers are not surprised when the version disappears.

## Design clients as tolerant readers to reduce version churn

Have clients ignore unknown response fields and not depend on field ordering, so
additive server changes never break them and the API can evolve within a major
version far longer.

**Why:** Strict clients that reject unknown fields force a version bump for every additive
change; tolerant readers absorb additions and cut the number of breaking releases.
