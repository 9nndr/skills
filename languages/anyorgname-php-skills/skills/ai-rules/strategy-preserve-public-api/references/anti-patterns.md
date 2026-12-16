---
parent-skill: strategy-preserve-public-api
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-preserve-public-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Preserve Public API

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Deleting a public member with no deprecation cycle | Consumers who upgrade within the same major version expect no breaks; a silent<br>removal violates that contract and strands their code. | Deprecate the member with a replacement, keep it functional across the current<br>major version, and remove it only in the next major with release notes. |
| Renaming a public method in place | Every caller of the old name breaks immediately, turning a cosmetic rename into a<br>widespread outage. | Add the new name as an alias that delegates to the old one, deprecate the old<br>name, and remove it only in a future major version. |
| Adding a required parameter to a public method | Every existing call becomes an error for missing an argument, breaking all callers<br>at once. | Add the parameter as optional with a safe default, or provide an overload, so<br>existing calls remain valid. |
