---
parent-skill: repository-pattern
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Repository Pattern

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Business rules buried in the repository | A repository is for storing and retrieving aggregates; hiding business rules in it scatters the domain and ties those rules to the data store. | Keep the repository focused on persistence and put business rules in the aggregate or an<br>application service that uses the repository. |
| A generic CRUD repository over every entity | A generic CRUD base treats all entities alike, ignoring aggregate boundaries and forcing meaningless methods onto types that do not need them. | Define a specific interface per aggregate with only the operations that aggregate genuinely<br>supports, expressed in its own vocabulary. |
| Callers touching the ORM alongside the repository | Mixing direct ORM access with the repository defeats the abstraction, so the data store can no longer be swapped and query logic lives in two places. | Route every access to the aggregate through its repository, adding a named method when a new<br>query is needed rather than reaching for the ORM. |
