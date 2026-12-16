---
parent-skill: kernel-main-module
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix Kernel (main module)

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Are you writing new kernel code, or editing an existing legacy code path?

├── Editing legacy path: → legacy — keep the existing legacy API and make a minimal local edit; do not rewrite to D7 opportunistically.

└── New code: Does the API you need exist in the D7 namespace (\Bitrix\Main\...)?

    ├── D7 exists: → d7 — use Application/Context/Request, Loader::includeModule, and EventManager.

    └── No D7 equivalent: → legacy — call the legacy API (e.g. CMain method) behind a thin adapter so call sites stay D7-shaped.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | D7 API (\Bitrix\Main\...) | Writing new code, or the surrounding code already uses D7 and a namespaced equivalent exists. | The needed capability only exists in the legacy API, or you are patching untested legacy code. |
| 2 | Legacy API behind a thin adapter | A capability exists only in the legacy API (CMain, CModule, $APPLICATION) but the caller is new code. | A D7 equivalent exists, since the adapter then only adds indirection. |
| 3 | Legacy API edited in place | You are fixing a bug inside existing legacy code and a rewrite is out of scope. | You are starting fresh, or the change is large enough to justify a scoped migration with sign-off. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| New code needs a kernel service (request, context, connection). | d7 — use Application::getInstance()->getContext() and its Request/connection accessors. | The service resolves without touching $APPLICATION or any superglobal. |
| You need to hook behavior onto a kernel or module event in new code. | d7 — register with EventManager::getInstance()->addEventHandler() and read the Event object. | The handler fires and receives an Event, and it is listed under the module event map. |
| You are fixing a bug in an existing legacy code path and a rewrite is not in scope. | legacy — make the smallest local edit to the legacy API; do not upgrade it to D7 as a side effect. | The diff is confined to the buggy statements and the legacy API surface is unchanged. |
| Code depends on classes from another module (iblock, sale, catalog). | d7 — call Loader::includeModule('iblock') and stop with an error if it returns false. | A missing module yields a handled error, not a fatal class-not-found. |
| The needed capability has no D7 equivalent (only a CMain/CModule/$APPLICATION method exists). | legacy — call the legacy method behind a thin adapter class with a D7-style signature. | Call sites depend on the adapter, and swapping the legacy call later needs no call-site edits. |
