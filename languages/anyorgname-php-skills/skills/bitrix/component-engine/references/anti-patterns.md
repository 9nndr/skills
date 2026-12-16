---
parent-skill: component-engine
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix Component Engine

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Caching personalized output under a shared key | A shared key serves one user's personalized render to others, a privacy and correctness breach. | Build personalized data uncached, or include the user group / identity in the<br>cache id so entries never cross users. |
| Echoing markup directly from component.php | Direct output bypasses template selection, the component's caching wrapper, and epilog wiring. | Fill `$arResult` and call `$this->includeComponentTemplate()`; put all markup in<br>`template.php`. |
| Business logic living in the template | Logic in the template breaks caching, blocks template reuse, and mixes concerns that are hard to test. | Move the logic into `component.php` and expose only the prepared data through<br>`$arResult`; leave presentation in the template. |
