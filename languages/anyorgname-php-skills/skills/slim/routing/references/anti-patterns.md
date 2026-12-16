---
parent-skill: routing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Slim Routing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| json_encode + echo instead of the response body | Echoing bypasses the response object, so the content-type header and status are wrong or missing. | Write the JSON to the body and set the header via the immutable response, then return it. |
| Hardcoding URL paths across the app | Hardcoded paths break the moment a route changes and there is no single source of truth for URLs. | Name routes and build URLs with the route parser `urlFor()`. |
| Business logic inside the route closure | Fat closures are untestable and duplicate logic that belongs in an injectable, reusable service. | Point the route at an invokable controller class resolved from the container, keeping the closure thin. |
