---
parent-skill: cycle-orm
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Spiral Cycle ORM

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Putting persistence methods on the entity | Cycle is a data-mapper ORM; persistence on the entity couples the domain model to the ORM and breaks the unit of work. | Persist through the entity manager (`$em->persist()`/`run()`) and keep entities as plain typed objects. |
| Loading all entities then filtering in PHP | Hydrating every row wastes memory and CPU and pushes work the database should do into the worker. | Filter with `select()->where(...)` and page with `->limit()`/`->offset()` so the database does the work. |
| Concatenating input into a Cycle query | Concatenated input is executed as SQL, reopening the injection hole the repository builder closes. | Pass values as `where('field', $value)` arguments so Cycle binds and escapes them. |
