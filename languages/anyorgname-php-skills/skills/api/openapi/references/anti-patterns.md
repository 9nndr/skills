---
parent-skill: openapi
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: OpenAPI 3 for PHP APIs

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Publishing a spec but never validating against it | Hand-rolled per-endpoint validation drifts from the spec, so the documented contract and the enforced one diverge. | Validate incoming requests against the spec with middleware (e.g.<br>league/openapi-psr7-validator) so the spec is the single enforced source of truth. |
| Embedding real tokens or internal endpoints in the public spec | A published spec is world-readable to its audience, so secrets and internal surfaces leak straight to clients. | Declare auth via securitySchemes with placeholder examples, scope the public spec to<br>public operations, and serve any internal spec behind authentication. |
| Writing the spec once and never regenerating it | The code evolves while the untouched spec rots, so published docs and generated clients become wrong. | Wire spec generation or validation into CI so the contract is regenerated or diffed<br>on every change and the build fails on drift. |
