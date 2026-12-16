---
parent-skill: d7-orm-queries
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix D7 ORM Queries

## Notes

- **The D7 ORM supersedes CIBlockElement for new reads** — The `\Bitrix\Main\ORM` DataManager API (getList with entity `Query`, references,
and runtime fields) matured on the D7 platform (main ~16+); the legacy
`CIBlockElement::GetList` remains for older code and iblock-specific properties.
