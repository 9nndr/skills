---
parent-skill: d7-orm-queries
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix D7 ORM Queries

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Ignoring the write result object | A failed write returns a Result with errors rather than throwing, so ignoring it<br>silently drops data and hides validation failures. | Check `$result->isSuccess()` and read `$result->getErrorMessages()`, handling or<br>surfacing failures before proceeding. |
| Interpolating user input into a filter key | Only filter values are parameterised, so an interpolated key is a direct SQL injection vector. | Whitelist the allowed field to a fixed set of literals and keep the untrusted<br>input in the filter value only. |
| Relying on the default select to load every column | Loading unused columns wastes IO and memory and makes the query's real<br>dependencies invisible. | Pass an explicit `select` naming exactly the fields and reference sub-fields the<br>code uses. |
