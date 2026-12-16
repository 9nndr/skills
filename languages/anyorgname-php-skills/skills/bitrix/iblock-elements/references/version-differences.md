---
parent-skill: iblock-elements
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix Iblock Elements

## Notes

- **The iblock ORM supersedes CIBlockElement on modern cores** — The D7 iblock ORM (`\Bitrix\Iblock\Elements\ElementTable` and generated
`Element<CODE>Table` entities) is the current API on modern cores (iblock ~20+);
`CIBlockElement` remains as the legacy facade that older code and some
workflow-aware writes still rely on.
- **PHP support tracks the Bitrix core version** — Modern Bitrix cores run the iblock module on PHP 7.4 through 8.2; the module and
its ORM were not certified past 8.2 at the time of writing, so avoid relying on
PHP 8.3+ syntax in iblock-adjacent code.
