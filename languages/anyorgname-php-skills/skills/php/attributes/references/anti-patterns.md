---
parent-skill: attributes
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/attributes/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Attributes

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Parsing docblocks by hand on PHP 8 | Docblock parsing is stringly-typed, invisible to the engine, and breaks silently when comments are stripped. | Declare the metadata as a native attribute class and read it with<br>`getAttributes()`, which the engine parses and IDEs verify. |
| Putting behavior inside the attribute class | An attribute is passive metadata; logic there executes unpredictably at Reflection<br>time and couples declaration to behavior. | Keep the attribute a plain data holder; put behavior in the consumer that reads it<br>via Reflection. |
| Reflecting attributes on every request | Repeated Reflection scans add avoidable per-request cost that grows with the number of annotated classes. | Resolve attributes once and cache the compiled map (route table, constraint list),<br>invalidating it only when source files change. |
