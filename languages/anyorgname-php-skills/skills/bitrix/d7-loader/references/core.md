---
parent-skill: d7-loader
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-loader/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix D7 Loader

## Always check the includeModule boolean result

Guard every `Loader::includeModule('iblock')` (or legacy
`CModule::IncludeModule`) with a check on its boolean return, and bail out early
when the module is missing.

**Why:** If the module is not installed the call returns false; using its classes anyway
raises a fatal "class not found" instead of a graceful, handled failure.

## Fail fast on a missing required module

When a module is required for the code to work at all, fail fast — throw a
`\Bitrix\Main\LoaderException` or a `\RuntimeException` immediately after a false
return — instead of continuing and letting a later call fatal.

**Why:** A clear exception at the inclusion point pinpoints the missing dependency; a
deferred fatal surfaces far from the real cause and is harder to diagnose.

## Include each module once, early, at the entry point

Include a module once near the top of the entry point (controller, component,
agent) that needs it, not repeatedly deep inside loops or helper functions; the
Loader already caches the result, so scatter buys nothing and hides dependencies.

**Why:** A single guarded inclusion at the boundary documents the dependency and keeps the
failure path in one place instead of duplicating checks everywhere.

## Degrade gracefully when a module is optional

When a module powers only an optional feature, branch on the false return and
degrade gracefully — hide the feature or use a fallback — rather than throwing.

**Why:** An optional integration such as `sale` or a reporting module should not take
down the whole page when it is absent on a given install.

## Register custom classes with registerAutoLoadClasses

For a custom module's classes that live outside the PSR-4 `lib/` convention, map
them with `Loader::registerAutoLoadClasses('vendor.module', [...])` inside the
module's `include.php` instead of hand-writing `require` calls.

**Why:** The Loader autoload map defers file loading until a class is first used and keeps
the module self-describing, unlike eager requires that always run.
