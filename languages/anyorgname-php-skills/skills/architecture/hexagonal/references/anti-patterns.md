---
parent-skill: hexagonal
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Hexagonal Architecture (Ports & Adapters)

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Adapters calling other adapters directly | Adapter-to-adapter calls route business flow around the domain, so logic and ordering rules escape the core and become untestable. | Route every cross-boundary flow through a driving port on the core, so the domain<br>orchestrates the driven adapters. |
| Core code importing the framework directly | A core that reaches for framework classes reverses the dependency direction and can no longer be tested or reused in isolation. | Depend on a port interface owned by the core and inject the framework-backed adapter from<br>the composition root. |
| A separate port for every single method | Over-fragmenting ports multiplies interfaces and wiring without improving cohesion, drowning the design in boilerplate. | Group operations that change together onto one cohesive port named for the capability it<br>provides, splitting only when responsibilities genuinely diverge. |
