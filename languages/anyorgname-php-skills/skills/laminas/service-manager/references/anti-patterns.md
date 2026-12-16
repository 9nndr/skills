---
parent-skill: service-manager
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laminas Service Manager

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing plain config values as services | The container is for objects that need construction; treating it as a key-value store scatters configuration and obscures where values come from. | Put the values under the merged `config` key and inject the needed slice into services through their factories. |
| Injecting the container into a service | This turns dependency injection into service location, hiding real dependencies and coupling the class to the container. | Inject the concrete collaborators through the constructor via a factory instead of the container. |
| Newing up a service's collaborators inside its factory | Hard-constructing collaborators bypasses their own factories and configuration, so overrides, delegators, and shared lifetimes are lost. | Resolve collaborators from the passed-in container (`$container->get(...)`) so their own wiring is honored. |
