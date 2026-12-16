---
parent-skill: d7-orm-queries
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-orm-queries/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix D7 ORM Queries

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Are you writing a new query, or editing an existing legacy CIBlockElement query?

├── Editing legacy query: → legacy — keep CIBlockElement::GetList and make a minimal local edit; do not rewrite to the ORM opportunistically.

└── New query: Does the query need to join a related entity that has no declared Reference field?

    ├── No ad hoc join needed: → orm — use DataManager getList with explicit select/filter/order and declared Reference fields for joins.

    └── Ad hoc join needed: → runtime — declare a runtime ReferenceField (or ExpressionField) inside this getList to express the one-off join.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | D7 ORM getList (DataManager) | Writing a new read, or the surrounding code already uses the ORM and the entity has a DataManager. | You are patching an existing legacy query, or the needed capability only exists in the legacy API. |
| 2 | Runtime ReferenceField / ExpressionField | You need a join or computed column for one query and adding a permanent Reference to the map is not warranted. | The same join is used across many queries — declare a Reference field on the entity map instead. |
| 3 | Legacy CIBlockElement::GetList edited in place | You are fixing a bug inside an existing legacy query and a rewrite to the ORM is out of scope. | You are writing new code, or the change is large enough to justify a scoped migration with sign-off. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A single query needs to join a related entity that has no declared Reference field. | runtime — add a runtime ReferenceField inside this getList and select the joined columns. | The join lives only in this query and the entity map gains no permanent field. |
| Multiple ORM add/update/delete calls must be atomic across one logical operation. | orm — start a connection transaction, run the writes, commit on success and rollback in a catch. | A failure mid-sequence leaves the database in its pre-transaction state. |
| The query may return many rows and the whole set does not need to be in memory at once. | orm — iterate with while ($row = $result->fetch()) instead of fetchAll(), and add limit/offset for paging. | Memory stays flat as rows are processed one at a time. |
| You are fixing a bug in an existing CIBlockElement::GetList call and a rewrite is not in scope. | legacy — make the smallest local edit to the legacy query; do not upgrade it to the ORM as a side effect. | The diff is confined to the buggy statements and the legacy API surface is unchanged. |
| New code reads rows from a Bitrix entity that has a DataManager. | orm — call EntityTable::getList with an explicit select, a value-only filter, and order. | The query returns typed rows via fetch()/fetchAll() with no legacy GetList call. |
| The query filters on a value that came from user input (query string, form, API body). | orm — keep the filter key a code literal and pass the validated input only as the filter value. | The generated SQL binds the input as a parameter and no user value appears in a filter key. |
