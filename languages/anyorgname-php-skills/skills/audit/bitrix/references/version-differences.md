---
parent-skill: bitrix
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — Bitrix Smells

## Notes

- **D7 API availability varies by core age** — The namespaced D7 kernel (`\Bitrix\Main\Application`, `Loader`, `EventManager`) is the
recommended API from the D7 platform (main ~14+), and BX_CRONTAB-based agent execution is
available across supported cores. On very old cores the D7 equivalents may be absent, so
legacy calls remain the only option and a migration finding is not always actionable.
