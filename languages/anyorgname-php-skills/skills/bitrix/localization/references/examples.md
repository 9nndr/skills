---
parent-skill: localization
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Localize a parameterized string with Loc and lang files

_A component template must show a translated "found N items" message in Russian
and English without hard-coding the text or gluing fragments._

## GOOD

```php version=8.2
// template.php
use Bitrix\Main\Localization\Loc;
Loc::loadMessages(__FILE__);

echo Loc::getMessage('VENDOR_CATALOG_FOUND', ['#COUNT#' => (int) $arResult['TOTAL']]);
```

```php version=8.2
// lang/ru/template.php
$MESS['VENDOR_CATALOG_FOUND'] = 'Найдено #COUNT# товаров';
```

```php version=8.2
// lang/en/template.php
$MESS['VENDOR_CATALOG_FOUND'] = 'Found #COUNT# items';
```

## Edge Cases

### Legacy code path being patched, not rewritten

_When: You are fixing an old template that already uses the global GetMessage_

```php version=8.2
// Keep the legacy call; just wire the parameter in place.
echo GetMessage('VENDOR_CATALOG_FOUND', ['#COUNT#' => (int) $arResult['TOTAL']]);
```

## BAD

```php version=8.2
// Hard-coded + concatenated fragments -> untranslatable, wrong word order per language
echo 'Найдено ' . $arResult['TOTAL'] . ' товаров';
```

## WHY

The good path loads the file's messages, uses one prefixed code with a `#COUNT#`
placeholder, and provides the same code in every language directory, so
translators own the whole sentence. The bad path hard-codes Russian text and
concatenates fragments, which cannot be translated and breaks word order in other
languages. The edge case keeps the legacy `GetMessage` when patching old code
instead of rewriting it to `Loc`.
