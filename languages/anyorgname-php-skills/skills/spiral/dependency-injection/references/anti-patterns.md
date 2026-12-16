---
parent-skill: dependency-injection
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Spiral Dependency Injection

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Registering every service as a singleton | Stateful services registered as singletons leak state across requests in the worker, causing subtle cross-request bugs. | Reserve singletons for genuinely stateless services; let stateful ones be constructed per use or per scope. |
| Constructing services with new inside consumers | Direct construction bypasses container bindings and configuration and makes the dependency impossible to swap or fake. | Depend on the interface and let the container supply the bound implementation. |
| Pulling services from the container at runtime | Service location hides dependencies, defeats autowiring, and makes the class hard to test in isolation. | Declare the dependency as a typed constructor parameter and let the container inject it. |
