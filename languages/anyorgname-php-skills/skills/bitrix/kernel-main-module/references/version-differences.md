---
parent-skill: kernel-main-module
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Bitrix Kernel (main module)

## Notes

- **D7 core API arrived with the D7 platform** — The namespaced D7 kernel (`\Bitrix\Main\Application`, `Context`, `Loader`,
`EventManager`) became the recommended core API from the D7 platform (main ~14+);
older projects mix it with the legacy `C*` classes.
- **PHP support tracks the Bitrix core version** — Modern Bitrix cores run on PHP 7.4 through 8.2; the kernel and stock modules were
not certified past 8.2 at the time of writing, so avoid relying on PHP 8.3+ syntax
in kernel-adjacent code.
