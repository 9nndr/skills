---
parent-skill: eloquent-relationships
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Eloquent Relationships

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Querying relationships inside an accessor | Every serialization or Blade render of the model fires the accessor's query,<br>reintroducing N+1 through the back door. | Eager load with withSum()/withCount() or compute the value from an already-loaded<br>relation instead of querying inside the accessor. |
| Mass-assigning request input into related models | An empty guard with raw request input lets an attacker set any column —<br>including foreign keys or role flags — through relationship writes. | Declare an explicit `$fillable` allow-list and pass only validated, named<br>attributes to relationship create/update methods. |
| Relying on lazy loading inside a loop | Lazy access in a loop is the direct cause of N+1; it degrades quietly until the<br>table grows and the endpoint times out. | Eager load the relation with with()/load() and enable preventLazyLoading in<br>development so the pattern cannot slip through. |
