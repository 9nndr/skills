---
parent-skill: mvc
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laminas MVC

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pulling services from the container inside a controller | Service location hides a controller's real dependencies, breaks static analysis, and makes the controller hard to test. | Declare a controller factory that resolves dependencies and passes them to the constructor. |
| Controller action containing persistence and domain logic | A fat action mixes HTTP concerns with domain logic, so it cannot be reused or unit-tested apart from the request cycle. | Keep the action thin — map input, call an injected domain service, and return a ViewModel or response. |
| Business logic in Module.php onBootstrap | onBootstrap runs on every request for the whole app, so heavy logic there slows all routes and couples the module to global bootstrap. | Attach a dedicated listener or service from onBootstrap and keep the logic in that class, invoked only for the events it needs. |
