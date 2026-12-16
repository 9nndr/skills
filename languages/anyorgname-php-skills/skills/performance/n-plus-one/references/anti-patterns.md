---
parent-skill: n-plus-one
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: N+1 Query Problem

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Caching the N+1 result instead of removing the N+1 | Caching hides the symptom for warm hits but leaves the underlying query storm on every miss and invalidation. | Fix the query with eager loading first, then add caching on top if the corrected<br>query is still hot. |
| Relying on lazy loading inside a render loop | Lazy loading defers the query to first access, which inside a loop means one query per element. | Eager load every relation the loop will read before iterating, and turn on<br>lazy-loading prevention so accidental lazy access is caught. |
| Loading every row into PHP to filter in memory | Pulling every row hydrates thousands of objects, so you swap a query problem for a memory and CPU problem. | Push filters, joins, and aggregates into the database query and eager load only<br>the needed relations and columns. |
