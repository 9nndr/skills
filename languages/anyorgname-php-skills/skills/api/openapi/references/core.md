---
parent-skill: openapi
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: OpenAPI 3 for PHP APIs

## Factor shared shapes into components and $ref them

Define reusable schemas, parameters, responses, and security schemes under
`components` and reference them with `$ref` instead of repeating inline definitions.

**Why:** Shared components keep the spec DRY, make client generators emit clean models, and
ensure one change updates every operation that references the shape.

## Validate requests against the spec at the trust boundary

Enforce the spec at runtime by validating incoming requests (and optionally
responses in tests) with middleware such as league/openapi-psr7-validator.

**Why:** Validating against the single source of truth rejects malformed input early and
guarantees the implementation cannot silently diverge from the published contract.

## Version the API and bump only on breaking changes

Carry a semantic `info.version`, expose a major version in the path or header
(`/v1`), and bump the major only for breaking changes while adding fields additively.

**Why:** Additive changes keep existing clients working; a clear versioning scheme signals
when consumers must migrate and lets old and new run side by side.
