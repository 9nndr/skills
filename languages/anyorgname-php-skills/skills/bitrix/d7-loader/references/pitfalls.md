---
parent-skill: d7-loader
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix D7 Loader

## Referencing module classes before the module is included

Using a module class such as `\Bitrix\Iblock\ElementTable` before
`Loader::includeModule('iblock')` has run throws a fatal "class not found".

**Why:** Autoloading for a module's namespace is only registered after the module is included.

**Fix:** Include the module first and check the boolean result; reference its classes only
after a successful inclusion, returning a handled error otherwise.

## Calling the Loader before the kernel is bootstrapped

In a standalone CLI script or cron entry, calling `Loader::includeModule()`
before including the Bitrix kernel prologue fails because the Loader class itself
is not yet defined.

**Why:** The Loader lives in the main module, which only exists after the kernel is bootstrapped.

**Fix:** Require the kernel bootstrap (for example the site's `prolog_before.php` /
DocumentRoot bootstrap) at the top of the script, then call the Loader.

## Passing the wrong module identifier

`includeModule` silently returns false for a mistyped or wrong identifier —
`catalog` vs `sale`, or a custom module's folder name vs its `vendor.module` id —
so the module never loads and later class use fatals.

**Why:** The Loader keys on the exact module id, and a typo looks identical to a missing module.

**Fix:** Use the exact module identifier (the folder name under `bitrix/modules`, e.g.
`vendor.mymodule`), and treat a false return as "not available" rather than
assuming a typo cannot happen.
