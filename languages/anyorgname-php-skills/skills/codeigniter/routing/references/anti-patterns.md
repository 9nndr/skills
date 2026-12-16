---
parent-skill: routing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CodeIgniter 4 Routing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Enforcing auth per action instead of per group | Per-action checks are easy to forget on a new action, leaving a route unprotected. | Put protected routes in a `group` with the auth filter so coverage is structural, not per-method. |
| Hardcoding URL paths across the app | Hardcoded paths break every time a route changes and drift out of sync with Routes.php. | Name routes and generate URLs with `route_to()` / `url_to()`. |
| Business logic inside Routes.php closures | Logic buried in Routes.php is untestable, unloadable by name, and hidden from the controller layer. | Route to a controller action and keep Routes.php limited to URL-to-handler mapping. |
