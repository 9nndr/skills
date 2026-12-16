---
parent-skill: cqrs
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CQRS (Command Query Responsibility Segregation)

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| A command that also queries and renders | A handler that both writes and reads recreates the mixed model CQRS removes, so the two responsibilities re-entangle and testing gets harder. | Keep the command handler to applying the change, and put any read shaping in a separate query<br>handler the caller invokes next. |
| A query handler that writes to the store | A read that secretly writes breaks the guarantee that queries are safe to cache and retry, and hides state changes on the read path. | Move any needed write into an explicit command, and keep the query handler purely returning<br>data. |
| Naming it CQRS but sharing one model | If both sides depend on the same mutable model, nothing is actually segregated and the pattern's clarity and independence are absent. | Give the write side its aggregate and the read side its own view-shaped model, even when they<br>read from the same database today. |
