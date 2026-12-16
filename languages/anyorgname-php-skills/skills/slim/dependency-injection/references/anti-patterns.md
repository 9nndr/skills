---
parent-skill: dependency-injection
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Slim Dependency Injection

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Injecting the container into a controller | Depending on the container hides real dependencies and turns the class into an untestable service locator. | Inject the specific services the controller needs as constructor parameters. |
| Constructing dependencies with new inside handlers | Hard-coding construction couples the handler to concrete classes and their own dependencies, defeating the container. | Register the service in the container and inject it so construction stays in one place. |
| Reaching for global singletons instead of the container | Global access bypasses the container, hides dependencies, and makes handlers impossible to test in isolation. | Register the service in the container and inject it into the handler or controller. |
