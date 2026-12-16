---
parent-skill: service-container
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laravel Service Container

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Adding bindings the container could autowire | Redundant bindings bloat service providers and drift from the constructor whenever a dependency changes. | Delete the binding and rely on automatic resolution; keep bindings only for interfaces, primitives, or custom construction. |
| Using app() as a global service locator | Service-locator calls hide a class's real dependencies and make it impossible to see or mock them from the signature. | Declare the dependency in the constructor so it is explicit and injected by the container. |
| Newing up dependencies inside the class | Hard-coding `new` bypasses the container, so the dependency cannot be swapped, mocked, or reconfigured. | Type-hint the dependency in the constructor and let the container inject it. |
