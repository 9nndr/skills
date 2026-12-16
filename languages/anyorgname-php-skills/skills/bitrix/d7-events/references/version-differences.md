---
parent-skill: d7-events
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix D7 Events

## Notes

- **The D7 EventManager supersedes AddEventHandler** — `\Bitrix\Main\EventManager` with `Event`/`EventResult` objects is the current D7
event API; the legacy `AddEventHandler()`/`ExecuteModuleEventEx()` functions
remain as a compatibility layer, and many core events are still raised the legacy
way.
