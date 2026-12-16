---
parent-skill: d7-loader
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix D7 Loader

## Recipe: Guarded Include

1. At the top of the entry point call
`if (!\Bitrix\Main\Loader::includeModule('iblock')) { ... }` and handle the false
branch before any module class is referenced.
   - Verify: A missing `iblock` module reaches the false branch instead of fataling later.
2. In the false branch, throw a `\Bitrix\Main\LoaderException` when the module is
required, or set a fallback and skip the feature when the module is optional.
   - Verify: Required-module failures raise a named exception; optional ones return a fallback.
3. Only after the guard passes, reference the module's namespaced classes (for
example `\Bitrix\Iblock\ElementTable`); autoloading is now wired up.
   - Verify: The module's classes resolve without a class-not-found error.
