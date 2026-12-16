---
parent-skill: component-engine
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A cached CBitrixComponent with a clean template

_A component renders a section's element list that is expensive to build and safe
to share across visitors once the section id and language are fixed._

## GOOD

```php version=8.2
// component.php
class SectionListComponent extends \CBitrixComponent
{
    public function onPrepareComponentParams($arParams): array
    {
        $arParams['SECTION_ID'] = (int) ($arParams['SECTION_ID'] ?? 0);
        $arParams['CACHE_TIME'] = (int) ($arParams['CACHE_TIME'] ?? 3600);
        return $arParams;
    }

    public function executeComponent(): void
    {
        $cacheKey = [$this->arParams['SECTION_ID'], LANGUAGE_ID];
        if ($this->startResultCache($this->arParams['CACHE_TIME'], $cacheKey)) {
            $this->arResult['ITEMS'] = $this->loadItems(); // expensive
            if (empty($this->arResult['ITEMS'])) {
                $this->AbortResultCache();        // never cache an empty list
            }
        }
        $this->includeComponentTemplate();
    }
}
```

## Edge Cases

### Per-request work that must run on cache hits

_When: A view counter must increment even when the template is served from cache_

```php version=8.2
// component_epilog.php — runs outside the cached template body
\Bitrix\Iblock\ElementTable::update(
    $arResult['CURRENT_ID'],
    ['SHOW_COUNTER' => ($arResult['SHOW_COUNTER'] ?? 0) + 1]
);
```

## BAD

```php version=8.2
// template.php — logic + query + unescaped output in the template
<?php
$items = \Bitrix\Iblock\ElementTable::getList([   // query in template -> stale on hit
    'filter' => ['=IBLOCK_SECTION_ID' => $_GET['section']],  // untrusted, unvalidated
])->fetchAll();
foreach ($items as $item) {
    echo '<li>' . $item['NAME'] . '</li>';        // unescaped -> XSS
}
```

## WHY

The good path normalizes params in `onPrepareComponentParams`, builds `$arResult`
inside a `startResultCache` keyed by every varying input, aborts on an empty
result, and renders through the template. The bad path queries and decides inside
the template — so the data goes stale on a cache hit and comes from an
unvalidated superglobal — and echoes values unescaped, an XSS hole. The edge case
shows moving per-hit work into `component_epilog.php`.
