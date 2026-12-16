---
parent-skill: rest-design
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: REST API Design

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Deeply nested resource paths for every relationship | Deep nesting couples clients to the hierarchy, produces many near-duplicate routes, and breaks when the relationship model changes. | Keep resources shallow (one level of nesting) and link related resources by id or hypermedia rather than nesting deeper. |
| Exposing internal database structure in the payload | The response then couples clients to your schema and can expose sensitive fields; any table refactor becomes a breaking change. | Map entities to explicit response DTOs or resource objects that expose only the public representation. |
| Encoding actions as verbs in the URL | Verb-in-URL routes duplicate what the HTTP method already expresses and produce an inconsistent, unpredictable surface. | Use the resource noun with the appropriate method — GET/POST/DELETE on `/orders` and `/orders/{id}`. |
