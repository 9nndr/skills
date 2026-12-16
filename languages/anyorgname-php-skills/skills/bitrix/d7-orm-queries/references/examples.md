---
parent-skill: d7-orm-queries
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Query an entity with a value-only filter and explicit select

_A controller lists active elements of one section, filtered by an untrusted
section id from the query string, and joins the section name._

## GOOD

```php version=8.2
use Bitrix\Main\Loader;
use Bitrix\Iblock\ElementTable;

if (!Loader::includeModule('iblock')) {
    throw new \RuntimeException('iblock module is not installed');
}

$sectionId = (int) $request->getQuery('section'); // validated, cast to int
if ($sectionId <= 0) {
    throw new \InvalidArgumentException('Invalid section');
}

$result = ElementTable::getList([
    'select' => ['ID', 'NAME', 'SECTION_NAME' => 'IBLOCK_SECTION.NAME'],
    'filter' => ['=ACTIVE' => 'Y', '=IBLOCK_SECTION_ID' => $sectionId],
    'order'  => ['SORT' => 'ASC'],
    'limit'  => 50,
]);

$items = [];
while ($row = $result->fetch()) {
    $items[] = $row;
}
```

## Edge Cases

### Atomic multi-write with a transaction

_When: Two writes must both succeed or both roll back_

```php version=8.2
$conn = \Bitrix\Main\Application::getConnection();
$conn->startTransaction();
try {
    $r1 = ElementTable::add($a);
    if (!$r1->isSuccess()) { throw new \RuntimeException('add failed'); }
    $r2 = ElementTable::update($id, $b);
    if (!$r2->isSuccess()) { throw new \RuntimeException('update failed'); }
    $conn->commitTransaction();
} catch (\Throwable $e) {
    $conn->rollbackTransaction();
    throw $e;
}
```

### Legacy query being patched, not rewritten

_When: Fixing a bug in an old file that already uses CIBlockElement_

```php version=8.2
// Keep the legacy API; just fix the filter value locally.
$rs = CIBlockElement::GetList([], ['ACTIVE' => 'Y', 'SECTION_ID' => $sectionId]);
```

## BAD

```php version=8.2
// Interpolated filter key from input → SQL injection; no select; fetchAll unbounded
$field = $_GET['field'];
$result = ElementTable::getList([
    'filter' => ['=' . $field => $_GET['value']],
]);
$items = $result->fetchAll();
```

## WHY

The good path includes the module first, validates and casts the input, keeps the
filter keys as code literals with the input only in values, selects just the
needed columns (joining the section name through a reference), and streams rows
with fetch(). The bad path builds a filter key from `$_GET['field']`, which the
ORM compiles into SQL literally — a direct injection vector — omits `select`, and
calls `fetchAll()` on an unbounded query. The transaction edge case shows atomic
writes with commit/rollback; the legacy edge case keeps CIBlockElement when only
patching old code.
