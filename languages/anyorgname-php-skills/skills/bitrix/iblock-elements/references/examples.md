---
parent-skill: iblock-elements
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Read a filtered element list safely via the D7 ORM

_A public catalog page lists active elements of a section chosen by a request
parameter, showing only name and a picture, in a Bitrix project._

## GOOD

```php version=8.2
use Bitrix\Main\Application;
use Bitrix\Main\Loader;
use Bitrix\Iblock\Elements\ElementTable;

if (!Loader::includeModule('iblock')) {
    throw new \RuntimeException('iblock module is not installed');
}

$request   = Application::getInstance()->getContext()->getRequest();
$sectionId = (int) $request->getQuery('section');   // untrusted -> validated
if ($sectionId <= 0) {
    throw new \InvalidArgumentException('Invalid section');
}

$rows = ElementTable::getList([
    'select' => ['ID', 'NAME', 'PREVIEW_PICTURE'],   // only what we render
    'filter' => [
        '=IBLOCK_ID'         => CATALOG_IBLOCK_ID,     // constant key
        '=IBLOCK_SECTION_ID' => $sectionId,            // value from input
        '=ACTIVE'            => 'Y',                    // public activity filter
    ],
    'order' => ['SORT' => 'ASC'],
    'limit' => 20,
])->fetchAll();
```

## Edge Cases

### Legacy code path being patched, not rewritten

_When: You are fixing a bug in an old file that already uses CIBlockElement_

```php version=8.2
// Keep the legacy call; just fix the checked value and filter key locally.
$sectionId = (int) ($_REQUEST['section'] ?? 0);
$res = CIBlockElement::GetList(
    ['SORT' => 'ASC'],
    ['IBLOCK_ID' => CATALOG_IBLOCK_ID, 'SECTION_ID' => $sectionId, 'ACTIVE' => 'Y'],
    false,
    ['nPageSize' => 20],
    ['ID', 'NAME', 'PREVIEW_PICTURE']
);
```

### Bulk-load properties instead of per-row fetches

_When: The list also needs a property and you want to avoid N+1 queries_

```php version=8.2
// Collect ids first, then load all property values in one call.
$ids  = array_column($rows, 'ID');
$vals = CIBlockElement::GetElementValues($ids, ['PROPERTY_ARTICLE']);
```

## BAD

```php version=8.2
// No inclusion check + input picks the filter key/field -> filter injection + fatal
$filter = [$_GET['field'] => $_GET['value']];
\Bitrix\Iblock\Elements\ElementTable::getList(['filter' => $filter])->fetchAll();
```

## WHY

The good path checks `Loader::includeModule`, reads the section id through the
kernel Request and casts it, then binds it only as a filter *value* under fixed
keys while enforcing `ACTIVE => 'Y'` and a bounded select. The bad path skips the
inclusion check (fatal class-not-found when the module is absent) and lets the
request choose both the filter key and value, which is a direct filter-injection
vector. The first edge case shows a minimal in-place legacy fix; the second shows
bulk-loading properties to avoid the N+1 pitfall.
