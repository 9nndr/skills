---
parent-skill: middleware
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Slim Middleware

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Swallowing exceptions in middleware | Swallowed exceptions hide failures and return misleading 200 responses, masking real errors. | Let exceptions reach the error middleware, or rethrow after logging so the failure is visible. |
| Relying on implicit middleware ordering | Implicit ordering is fragile; a reorder or new file silently changes when auth or parsing runs. | Register middleware in one place with the intended onion order documented and grouped. |
| Middleware that mutates state instead of the message | Global side effects are invisible, order-dependent, and untestable, breaking the composable pipeline. | Pass data forward as request attributes on the delegated request instead of via global state. |
