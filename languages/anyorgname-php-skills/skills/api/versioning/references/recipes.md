---
parent-skill: versioning
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: API Versioning

## Recipe: Introduce New Version

1. Classify the change against the breaking-vs-additive rule; only proceed to a new
version if it removes/renames a field, changes a type, tightens validation, or
alters default behavior.
   - Verify: The change is documented as breaking, or shipped additively within the current version instead.
2. Add the new major version (for example a `/v2` route group or `v2` media type)
that reuses the shared domain and applies version-specific request/response DTOs,
while `/v1` keeps running unchanged.
   - Verify: Both v1 and v2 respond correctly and share the same underlying service layer.
3. Emit `Deprecation` and `Sunset` headers on v1 responses, publish the migration
guide and removal date, and remove v1 only after the announced window closes.
   - Verify: v1 responses carry the deprecation and sunset headers and v1 stays live until the sunset date.
