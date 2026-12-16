---
parent-skill: d7-events
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Bitrix D7 Events

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Are you registering a new handler, or editing an existing legacy AddEventHandler call?

├── Editing legacy handler: → legacy — keep the existing AddEventHandler call and make a minimal local edit; do not rewrite it to EventManager opportunistically.

└── New handler: Is this a handler that belongs to a module and should fire on every request it is active for?

    ├── Module-scoped handler: → eventmanager-include — register via EventManager in the module include.php, pointing at a static handler method with an explicit sort.

    └── Ad hoc handler: → eventmanager-runtime — call addEventHandler at runtime for this request only when the hook is genuinely one-off and not module-wide.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | EventManager registration in module include.php | The handler belongs to a module and should fire on every request the module is active for. | The hook is genuinely one-off for a single request, or you are patching legacy code. |
| 2 | Runtime addEventHandler via EventManager | You need a hook only for the current request or a specific script, not across the whole module. | The handler is module-wide — put it in include.php so it is registered consistently. |
| 3 | Legacy AddEventHandler edited in place | You are fixing a bug inside an existing legacy handler registration and a rewrite is out of scope. | You are adding a new handler, or the change is large enough to justify a scoped migration with sign-off. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A handler must stop or modify the operation that raised the event. | eventmanager — return an EventResult (for example EventResult::ERROR) from the handler rather than throwing. | The event system observes the EventResult and halts or continues accordingly. |
| You are fixing a bug in an existing AddEventHandler registration and a rewrite is not in scope. | legacy — make the smallest local edit to the legacy registration; do not upgrade it to EventManager as a side effect. | The diff is confined to the buggy statements and the legacy API surface is unchanged. |
| A module must handle an event (its own or another module's) whenever it is active. | eventmanager-include — register via EventManager in the module include.php, targeting a static handler method. | The handler fires on a fresh request without any page-level registration. |
| Only the current request or a specific script needs to hook an event. | eventmanager-runtime — call EventManager::addEventHandler at runtime for this request only. | The hook is not registered globally and does not affect other requests. |
| Two or more handlers listen to the same event and their execution order matters. | eventmanager — pass an explicit sort to addEventHandler (lower runs first) instead of relying on registration order. | Reordering the registration calls does not change the observed run order. |
