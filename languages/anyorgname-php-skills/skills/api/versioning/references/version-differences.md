---
parent-skill: versioning
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: API Versioning

## Notes

- **Sunset header is standardized by RFC 8594** _(PHP >=8.1)_ — The `Sunset` HTTP header is defined by RFC 8594 and carries an HTTP-date; pair it
with the `Deprecation` header (RFC 9745) so tooling can detect both the deprecated
state and the removal date.
