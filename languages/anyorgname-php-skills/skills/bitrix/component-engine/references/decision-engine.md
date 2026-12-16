---
parent-skill: component-engine
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/component-engine/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix Component Engine

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Is the code you are writing data/logic, or is it presentation markup?

├── Data or logic: Is the data expensive to build and safe to reuse across requests?

│   ├── Expensive and reusable: → cached — wrap the build in startResultCache with a key of all varying inputs, fill arResult, and AbortResultCache on empty/error.

│   └── Per-user or trivial: → component — build arResult directly in executeComponent without result cache (or cache only the shared part) for per-user or cheap data.

└── Presentation markup: → template — read arResult/arParams in template.php and emit escaped markup; do not query or mutate data there.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Build data in component.php inside startResultCache | The data is expensive to build and identical for many requests once the varying inputs are in the cache key. | The data is per-user or session-specific, or so cheap that caching adds more overhead than it saves. |
| 2 | Build data in component.php without result cache | The data is per-user, personalized, or trivial to compute, so caching would leak between users or waste effort. | The data is expensive and shareable, where a keyed result cache would cut load substantially. |
| 3 | Emit escaped markup in template.php | The code only formats and displays already-prepared arResult/arParams values. | The code needs to query, mutate, or re-fetch data, which belongs in the component instead. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The data is expensive to build and identical for many requests given its inputs. | cached — wrap the build in startResultCache with a key of all varying inputs, then endResultCache; AbortResultCache on empty. | The cache id includes every varying input and an empty/errored build is not cached. |
| You need to fetch or compute data that the view will render. | component — do it in executeComponent (or a helper it calls), fill $arResult, and keep queries out of the template. | The template contains no queries; all rendered data comes from $arResult. |
| The component receives parameters that arrive as raw strings and need types and defaults. | component — normalize and default them in onPrepareComponentParams so the rest of the lifecycle trusts $arParams. | $arParams values have their expected types and defaults before executeComponent runs. |
| The data depends on the current user, basket, or session and must not be shared. | component — build it uncached in executeComponent, or include the user group in the key so entries never cross users. | No user sees another user's cached result; personalized data is not stored under a shared key. |
| You are outputting arResult/arParams values into HTML, an attribute, or JavaScript. | template — escape for the context (htmlspecialcharsbx for HTML, CUtil::JSEscape for JS) instead of echoing raw. | Every dynamic value in the template is escaped for its output context. |
