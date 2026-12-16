---
parent-skill: component-engine
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix Component Engine

## Abort the result cache on error or empty data

Call `$this->AbortResultCache()` when the component hits an error or produces no
meaningful data (missing element, empty list you do not want to persist) instead
of letting `endResultCache()` store the failure.

**Why:** Without an abort, an empty or errored render is cached and served to every
subsequent visitor until the TTL or a tag clears it.

## Render through includeComponentTemplate after filling arResult

Fill `$this->arResult` fully in `executeComponent()`, then render with
`$this->includeComponentTemplate()`; do not echo markup directly from
`component.php`.

**Why:** includeComponentTemplate selects the active template and applies the component's
caching and epilog wiring, which direct output in component.php bypasses.

## Normalize parameters in onPrepareComponentParams

Normalize and default incoming parameters in `onPrepareComponentParams()` —
cast types, apply defaults, and trim — so `executeComponent()` and the template
can trust `$arParams`.

**Why:** Parameters arrive as raw strings from the page or parent; normalizing once at the
boundary avoids scattered casts and inconsistent defaults downstream.
