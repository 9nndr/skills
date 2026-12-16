---
parent-skill: routing-controllers
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Drupal Routing and Controllers

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Enforcing authorization inside the controller body | In-body checks are easy to forget or bypass and duplicate what the routing layer enforces uniformly. | Declare access in the route `requirements` (`_permission` or `_custom_access`) so it runs before the controller. |
| Business logic inside the controller | Fat controllers are hard to test and duplicate logic that belongs in a reusable, injectable service. | Keep controllers thin: parse the request, call an injected service, and return a render array or response. |
| Loading the entity manually instead of upcasting | Manual loads skip the automatic 404 for missing entities and duplicate the upcasting Drupal already provides. | Name the placeholder after the entity type (`{node}`) and type-hint the loaded entity in the controller. |
