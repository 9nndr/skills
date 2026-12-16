---
parent-skill: strategy-explicit-over-magic
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-explicit-over-magic/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Explicit Over Magic

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pulling config from a global singleton mid-logic | The hidden dependency makes the function impossible to understand or test in<br>isolation and couples it to global setup order. | Accept the configuration or service as an explicit constructor or method<br>parameter so the dependency is visible and injectable. |
| A magic getter that performs side effects | Readers assume reading a property is cheap and pure; hiding a database call or<br>mutation there produces surprising cost and bugs. | Expose the behavior as an explicitly named method whose name signals that work<br>happens, such as loadOrders rather than a magic orders property. |
| Stringly-typed dynamic dispatch on user data | Dynamic dispatch on strings hides the set of valid actions from tooling and can<br>become an execution hole when the string is externally influenced. | Use an explicit match or an allowlisted map from known keys to concrete handlers,<br>so the valid actions are visible and bounded. |
