---
parent-skill: kernel-main-module
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Read and validate request input via the D7 kernel

_A controller needs an integer `id` from the query string in a Bitrix project and
must include a module before using its ORM._

## GOOD

```php version=8.2
use Bitrix\Main\Application;
use Bitrix\Main\Loader;

if (!Loader::includeModule('iblock')) {
    throw new \RuntimeException('iblock module is not installed');
}

$request = Application::getInstance()->getContext()->getRequest();
$id = (int) $request->getQuery('id');
if ($id <= 0) {
    throw new \InvalidArgumentException('Invalid id');
}
// $id is now validated; safe to pass to the ORM
```

## Edge Cases

### Legacy code path being patched, not rewritten

_When: You are fixing a bug in an old file that already uses the legacy API_

```php version=8.2
// Keep the legacy call; just fix the checked value locally.
if (!CModule::IncludeModule('iblock')) {
    return;
}
$id = (int) ($_REQUEST['id'] ?? 0);
```

### CLI or agent entry with no HTTP request

_When: Running from cron/agent where there is no query string_

```php version=8.2
// Read the id from arguments instead of the Request in a CLI context.
$id = (int) ($argv[1] ?? 0);
```

## BAD

```php version=8.2
// No inclusion check + raw superglobal → fatal if module missing, unvalidated input
\Bitrix\Iblock\ElementTable::getById($_GET['id']);
```

## WHY

The good path checks `Loader::includeModule` before using the module's ORM and reads
input through the kernel Request, then validates it. The bad path skips the inclusion
check (fatal class-not-found when the module is absent) and feeds an unvalidated
superglobal straight into a query. The legacy edge case shows a minimal in-place fix
that keeps the existing API rather than rewriting it.
