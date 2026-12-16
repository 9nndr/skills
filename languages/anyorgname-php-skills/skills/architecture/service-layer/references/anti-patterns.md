---
parent-skill: service-layer
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/service-layer/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Service Layer (Application Services)

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| One god service for a whole module | A god service becomes a change magnet with tangled dependencies, and its methods share no cohesion beyond belonging to the same noun. | Split it into one focused application service per use case, each depending only on the<br>collaborators that use case needs. |
| Business logic living in the controller | Logic in the controller cannot be reused outside HTTP and mixes delivery concerns with the use case, so the service layer's purpose is lost. | Extract the orchestration and transaction into an application service the controller invokes<br>with a plain input object. |
| Returning the ORM entity from the service | Handing back a mutable ORM entity lets the delivery layer change persistent state and couples views to the database schema. | Return a plain result DTO with just the data the caller needs, mapping from the entity inside<br>the service. |
