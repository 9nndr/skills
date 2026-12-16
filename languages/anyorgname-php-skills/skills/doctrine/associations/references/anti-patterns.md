---
parent-skill: associations
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Doctrine Associations

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Typing a to-many association as a plain array | Doctrine hydrates to-many sides as a Collection (PersistentCollection); a plain array breaks lazy loading and change tracking on the relation. | Initialize the property to a `new ArrayCollection()` in the constructor and type it as `Collection`. |
| Blanket cascade including refresh and detach | cascade all includes refresh and detach, propagating operations across the graph in ways that trigger extra queries and unexpected state resets. | List only the cascades the aggregate needs, typically just persist and remove within the aggregate root. |
| Marking associations EAGER to avoid thinking about fetching | EAGER pulls the related graph on every query of the parent, so unrelated read paths pay for joins and hydration they never use. | Keep the mapping LAZY and add a targeted fetch join in the specific queries that traverse the association. |
