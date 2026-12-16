---
parent-skill: component-engine
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix Component Engine

## Recipe: Build Cached Component

1. In `component.php`, declare
`class MyComponent extends \CBitrixComponent` and normalize inputs in
`onPrepareComponentParams(array $arParams): array`.
   - Verify: $arParams is typed and defaulted before executeComponent runs.
2. In `executeComponent()`, wrap the build with
`if ($this->startResultCache(false, [$this->arParams['ID'], LANGUAGE_ID])) {
... $this->arResult = ...; if (empty($this->arResult)) $this->AbortResultCache();
}`.
   - Verify: The cache key includes every varying input and empty results are aborted.
3. After filling `$arResult`, call `$this->includeComponentTemplate();` and keep all
markup in `template.php`, where values are escaped on output.
   - Verify: No markup is echoed from component.php and template output is escaped.

## Recipe: Write Template

1. Begin `template.php` with the standard guard
`if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();` so the
template is never executed directly.
   - Verify: The template exits when accessed outside the component context.
2. Iterate `$arResult['ITEMS']` and output each value escaped, e.g.
`<?= htmlspecialcharsbx($item['NAME']) ?>`, without querying or mutating data.
   - Verify: Every dynamic value is escaped and no data access happens in the template.
3. Put per-request work that must run even on a cache hit (hit counters, view
logging) in `component_epilog.php`, which runs outside the cached template body.
   - Verify: Per-request side effects run on cache hits via the epilog, not the cached body.
