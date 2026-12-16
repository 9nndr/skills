---
parent-skill: d7-loader
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Guard a module inclusion and branch on required vs optional

_A controller needs the `iblock` module (required) and optionally enriches output
from the `sale` module if it is installed._

## GOOD

```php version=8.2
use Bitrix\Main\Loader;
use Bitrix\Main\LoaderException;

// Required module — fail fast with a named exception.
if (!Loader::includeModule('iblock')) {
    throw new LoaderException('iblock module is not installed');
}

// Optional module — degrade gracefully.
$hasSale = Loader::includeModule('sale');

$elements = \Bitrix\Iblock\ElementTable::getList(['select' => ['ID', 'NAME']]);
if ($hasSale) {
    // enrich with pricing only when sale is available
}
```

## Edge Cases

### Legacy code path being patched, not rewritten

_When: You are fixing a bug in an old file that already uses the legacy API_

```php version=8.2
// Keep the legacy call; just add the missing guard locally.
if (!CModule::IncludeModule('iblock')) {
    return;
}
```

### Optional feature toggled by module presence

_When: A widget should simply disappear when its module is absent_

```php version=8.2
if (!\Bitrix\Main\Loader::includeModule('vote')) {
    return ''; // render nothing instead of crashing
}
```

## BAD

```php version=8.2
// No check → fatal class-not-found when iblock is missing
\Bitrix\Main\Loader::includeModule('iblock');
\Bitrix\Iblock\ElementTable::getList([]);
```

## WHY

The good path checks each inclusion: it throws immediately for the required
`iblock` module (naming the real cause) and only branches into `sale` features
when that optional module actually loaded. The bad path ignores the return value,
so on an install without `iblock` the next class reference fatals with a message
that hides the missing dependency. The legacy edge case keeps `CModule` in place
when merely patching old code.
