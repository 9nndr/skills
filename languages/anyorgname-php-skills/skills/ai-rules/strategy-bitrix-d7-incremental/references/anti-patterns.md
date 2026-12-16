---
parent-skill: strategy-bitrix-d7-incremental
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-bitrix-d7-incremental/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Incremental Bitrix D7 Migration

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Rewriting the whole portal to D7 at once | A big-bang cutover changes hundreds of interdependent paths at once, so any<br>regression is nearly impossible to isolate and the whole portal is at risk. | Migrate one entity or module at a time behind a seam, verifying the portal after<br>each step, and keep legacy running until the last consumer moves. |
| Deleting legacy code before consumers migrate | Removing legacy code that is still in use breaks the pages that depend on it and<br>makes the migration impossible to roll back. | Keep legacy in place until every consumer uses the D7 path, then remove it in a<br>later, isolated step. |
| Mixing legacy and D7 access inside one function | Mixing the two styles in one unit blurs the migration seam, duplicates caching and<br>filtering logic, and makes the code hard to reason about or finish migrating. | Keep each function on a single access style; put the D7 code behind the seam and<br>call the seam, not the legacy API, from migrated units. |
