---
parent-skill: iblock-elements
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix Iblock Elements

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Are you writing new element code, or editing an existing legacy CIBlockElement path?

├── Editing legacy path: → legacy — keep the existing CIBlockElement call and make a minimal local edit; do not rewrite to the ORM opportunistically.

└── New code: Does the operation need a legacy-only feature (workflow/BizProc hooks, `CIBlockElement::Add` side effects, deep GetList mode)?

    ├── No legacy-only feature: → d7 — use ElementTable/getList with select, filter, and PropertyValues; pass user input only as filter values.

    └── Needs legacy-only feature: → legacy — call CIBlockElement (e.g. Add/Update with workflow) behind a thin repository so call sites stay D7-shaped.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | D7 ORM (ElementTable / ElementObject) | Writing new element reads or writes and no legacy-only feature (workflow, deep GetList mode) is needed. | The operation depends on a CIBlockElement-only side effect, or you are patching untested legacy code. |
| 2 | Legacy CIBlockElement behind a repository | A needed capability exists only in CIBlockElement (workflow-aware Add/Update, legacy GetList mode) but the caller is new code. | The D7 ORM already covers the operation, since the wrapper then only adds indirection. |
| 3 | Legacy CIBlockElement edited in place | You are fixing a bug inside existing CIBlockElement code and a rewrite is out of scope. | You are starting fresh, or the change is large enough to justify a scoped ORM migration with sign-off. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| New code needs one element by id together with its property values (detail view). | d7 — load the element via ElementTable::getByPrimary/getList with the PropertyValues collection in one pass. | The element and its properties load without a per-property query loop. |
| You are fixing a bug in existing CIBlockElement code and a rewrite is not in scope. | legacy — make the smallest local edit to the CIBlockElement call; do not upgrade it to the ORM as a side effect. | The diff is confined to the buggy statements and the legacy API surface is unchanged. |
| New code reads a list of elements with a filter and paging. | d7 — ElementTable::getList(['select' => [...], 'filter' => [...], 'limit' => N]); pass user input as filter values only. | The query selects only rendered fields, pages via limit/offset, and no user input reaches a filter key. |
| The filter value comes from the request (search term, property id, section id). | d7 — validate and cast the value, then bind it under a fixed filter key; never let input choose the key, field, or operator. | The filter key/field/operator are constants in code and only the value derives from input. |
| New code creates or updates an element and does not depend on BizProc/workflow side effects. | d7 — use the ORM ElementObject (add()/save()) and set property values through the object's PropertyValues. | The add/update returns a result object whose success is checked before proceeding. |
| A create/update must fire CIBlockElement-only side effects (workflow, legacy events, GetList compatibility mode). | legacy — call CIBlockElement::Add/Update behind a repository, then check LAST_ERROR and expose a D7-style result. | Call sites depend on the repository, and CIBlockElement::LAST_ERROR is checked after every write. |
