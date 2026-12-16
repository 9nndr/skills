---
parent-skill: iblock-elements
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix Iblock Elements

## Filter active and date-active fields on the public side

On the public frontend, filter lists with `ACTIVE => 'Y'` and respect the
activity dates (`ACTIVE_DATE_FROM`/`ACTIVE_DATE_TO`, or the ORM equivalent) so
drafts and expired elements are not shown; only admin/edit contexts may drop them.

**Why:** Bitrix does not apply activity filtering automatically at the ORM/legacy query
layer, so omitting it leaks inactive or scheduled content to visitors.

## Include the iblock module before touching elements

Guard element access with `\Bitrix\Main\Loader::includeModule('iblock')` (or the
legacy `CModule::IncludeModule('iblock')`) and bail out when it returns false,
before referencing `CIBlockElement` or any `\Bitrix\Iblock\...` class.

**Why:** Both the legacy class and the D7 ORM classes are autoloaded only after the iblock
module is included; using them earlier raises a fatal class-not-found.

## Select only needed fields for lists, full record for detail

For a list, select only the fields and properties you render and page with
`limit`/`offset` (D7) or `nPageSize` (legacy); for a detail view load the single
element by id and its properties in one pass.

**Why:** Lists that select every property or fetch each element's properties in a loop
cause an N+1 query storm; detail pages need the full record but only once.

## Access properties through the proper collection, not GetNext loops

Read D7 element properties via the object's `getValue()` on the `PropertyValues`
collection (or a `withProperties`/`->fill()` load); in legacy code use
`CIBlockElement::GetProperty` / `GetElementValues` in bulk rather than one call
per property per row.

**Why:** Per-row, per-property fetches multiply queries; the collection and bulk helpers
load all requested property values in a bounded number of queries.
