---
parent-skill: component-engine
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix Component Engine

## Cache key that omits a varying input

Passing `startResultCache()` a key that leaves out an input which changes the
output (a filter param, language, section id) makes different requests collide on
one cache entry.

**Why:** The first request's rendered result is replayed for every other input value until the entry expires.

**Fix:** Build the cache id from all varying inputs — the relevant `$arParams`, plus
language/site/user-group when they affect output — so each combination caches
separately.

## Caching an empty or errored result

Letting `endResultCache()` run after the build produced no data (element not
found, query failed) stores the empty state and serves it to everyone until the
cache clears.

**Why:** A cached failure turns a transient error into a persistent one for all subsequent visitors.

**Fix:** Call `$this->AbortResultCache()` before returning when the build is empty or
errored so the failure is never persisted.

## Querying data from inside the template

Running a query or calling the ORM/CIBlockElement inside `template.php` couples
data access to markup and, when the template is cached, the query stops running on
cache hits so the data silently goes stale.

**Why:** The cached template body is not re-executed on a hit, so template-side queries produce stale or missing data.

**Fix:** Move all data access into `component.php`/`$arResult`; if per-request work must
run on every hit, use `component_epilog.php`.

## Echoing arResult values without escaping

Emitting `<?= $arResult['NAME'] ?>` without escaping outputs content- or
user-derived data raw, which is a stored/reflected XSS vector.

**Why:** Passing data through the component does not sanitize it; the template is the output boundary that must escape.

**Fix:** Escape for the output context — `htmlspecialcharsbx()` for HTML,
`CUtil::JSEscape()` for JavaScript — on every dynamic value in the template.
