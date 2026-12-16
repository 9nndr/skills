---
parent-skill: versioning
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: API Versioning

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Forking the whole codebase per version | Duplicated code doubles maintenance and lets versions drift; a bug fixed in one version silently persists in the other. | Share the domain and transform to each version at the edge with version-specific request/response DTOs and a thin routing layer. |
| Exposing minor and patch versions in the URL | Clients then pin to exact minor versions and must change their code for every backward-compatible release, defeating the point. | Expose only the major version in the surface and manage minor changes additively behind it. |
| Cutting a new version for every change | Versioning everything fragments the surface into many near-identical versions that all must be maintained and documented. | Reserve version bumps for breaking changes and ship additive changes within the current major version. |
