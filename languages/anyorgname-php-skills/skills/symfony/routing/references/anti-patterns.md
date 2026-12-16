---
parent-skill: routing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Routing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| One catch-all route dispatching by a path segment | A catch-all bypasses Symfony's matcher, so requirements, method restrictions, and<br>URL generation no longer work, and the API surface is invisible to tooling. | Declare one explicit `#[Route]` per action with its own path, methods, and name so<br>the router handles matching and generation. |
| Hardcoding URL paths in templates and redirects | A hardcoded path breaks silently the moment the route pattern changes, and there<br>is no compile-time or console check to catch the drift. | Generate URLs by route name with `generateUrl()` / the `path()` Twig helper so a<br>route change updates every link automatically. |
| Branching on HTTP method inside one open route | It hides the real API surface from `debug:router`, defeats method-based<br>content negotiation, and returns 200 instead of 405 for wrong verbs. | Split the verbs into separate routes with `methods:` each, or use one action per<br>method so the router enforces the contract. |
