---
parent-skill: controllers
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CakePHP Controllers

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Echoing output and calling exit from an action | Bypassing the response pipeline skips middleware, view rendering, and error handling, and makes the action untestable. | Build and return a Response object (JSON, redirect, or rendered view) instead. |
| Business and query logic packed into the action | A fat action cannot be reused or unit-tested apart from the HTTP cycle and duplicates logic across actions. | Move query logic to Table finders and business rules to services, leaving the action to orchestrate. |
| Reading input from PHP superglobals | Superglobals bypass the request object's normalization and make the action impossible to test with a mocked request. | Use `$this->request->getData()`, `getQuery()`, and `getParam()` instead. |
