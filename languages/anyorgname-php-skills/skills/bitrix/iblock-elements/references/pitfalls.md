---
parent-skill: iblock-elements
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix Iblock Elements

## User input flowing into a filter key or field

Building a filter key from request data — e.g.
`$filter[$_GET['field']] = $value;` or concatenating a `runtime`/raw SQL
expression from input — lets a user inject arbitrary columns and SQL.

**Why:** Bitrix parameterizes filter values but emits keys, fields, and raw expressions into SQL verbatim.

**Fix:** Keep filter keys, fields, and operators as constants in code; whitelist any
input-selected field against a fixed allow-list and bind only validated values.

## Forgetting the active filter on public lists

A public list query without `ACTIVE => 'Y'` and the activity-date bounds returns
drafts, disabled, and scheduled elements to visitors.

**Why:** Bitrix does not filter inactive or future-dated elements automatically at the query layer.

**Fix:** Add `=ACTIVE => 'Y'` plus the activity-date conditions (or reuse the component's
standard public filter) on every frontend list, restricting the unfiltered query
to admin contexts.

## Fetching properties one element at a time

Calling `CIBlockElement::GetProperty` (or reloading the ORM property collection)
inside a list loop issues one or more queries per row, an N+1 explosion on large
lists.

**Why:** Per-row property fetches scale linearly with the result set and dominate page time.

**Fix:** Select the needed properties with the list query (D7 `PropertyValues` /
`withReferences`) or use `CIBlockElement::GetElementValues` to bulk-load
property values for all ids at once.

## Ignoring the result of an element write

Calling `CIBlockElement::Add` / `Update` (or ORM `save()`) and assuming success
hides validation failures; the legacy Add returns `false` and stores the reason
in `$el->LAST_ERROR`, while `save()` returns a result object.

**Why:** A silent write failure leaves the caller believing data was persisted when it was not.

**Fix:** For legacy, check the return value and read `$el->LAST_ERROR`; for the ORM,
branch on `$result->isSuccess()` and surface `getErrorMessages()`.
