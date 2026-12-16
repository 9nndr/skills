---
parent-skill: framework-structure
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Spiral Framework Structure

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Global mutable state for request data | In a persistent worker, global state survives the request and corrupts subsequent ones. | Pass request data explicitly or resolve it from the request-scoped container. |
| Scattering config and code outside the app tree | Off-convention paths break discovery, autoloading, and every contributor's mental model of the project. | Keep source in app/src and config in app/config; extend paths through the standard directories config. |
| Running business logic during boot | Boot-time side effects run once per worker start and are hard to test, and they slow startup. | Bootloaders should only register bindings and config; do runtime work inside services when invoked. |
