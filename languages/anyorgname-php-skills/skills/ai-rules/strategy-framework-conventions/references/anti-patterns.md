---
parent-skill: strategy-framework-conventions
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-framework-conventions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Follow Framework Conventions

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Rolling a custom router over the framework's | A parallel router duplicates the framework's middleware, caching, and named-route<br>features while diverging from every other route in the app. | Register routes through the framework's router and use its middleware and route<br>groups for cross-cutting behavior. |
| Introducing a global singleton beside the container | Global singletons hide dependencies, resist test doubles, and bypass the<br>lifecycle rules the container enforces for every other service. | Register the service as a shared binding in the container and inject it where it<br>is needed. |
| Hand-writing raw SQL access beside a first-class ORM | Bespoke data access loses the ORM's escaping, relations, events, and consistency<br>with existing models, and it multiplies the patterns future readers must learn. | Use the framework's models or query builder for standard access, reserving raw<br>SQL for the rare cases the ORM genuinely cannot express. |
