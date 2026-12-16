---
parent-skill: strategy-readonly-immutability
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-readonly-immutability/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Readonly and Immutability

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing shared mutable state in a global | Global mutable state couples unrelated code through hidden writes and makes behavior<br>depend on execution order, which is fragile and untestable. | Pass immutable values explicitly, and where shared state is unavoidable, wrap it in<br>a small owner with a controlled, minimal mutation surface. |
| Constructing empty then filling with setters | The object exists in an invalid, half-built state where any code that touches it<br>early sees inconsistent data, and it forces mutability that need not exist. | Pass all required values into the constructor so the object is complete and valid<br>the moment it exists. |
| Adding setters to a value object | Setters turn a value into a mutable, aliasable object, reintroducing exactly the<br>shared-mutation bugs immutability was meant to prevent. | Set all fields in the constructor as readonly and expose with-style methods that<br>return new instances for any change. |
