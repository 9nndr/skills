---
parent-skill: localization
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix Localization

## Notes

- **Loc supersedes the global GetMessage on modern cores** — The D7 `\Bitrix\Main\Localization\Loc` class (`getMessage`, `loadMessages`) is
the current API; the global `GetMessage()` and `IncludeModuleLangFile()` remain
as legacy helpers over the same lang files for older code.
- **PHP support tracks the Bitrix core version** — Modern Bitrix cores run the localization API on PHP 7.4 through 8.2; the API and
lang-file format were not certified past 8.2 at the time of writing, so avoid
relying on PHP 8.3+ syntax in localized code.
