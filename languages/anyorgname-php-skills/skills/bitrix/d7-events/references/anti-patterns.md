---
parent-skill: d7-events
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix D7 Events

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Registering a closure handler from include.php | A closure defined in include.php loads its whole enclosing scope eagerly, cannot<br>be autoloaded on demand, and is harder to test or unregister. | Move the handler into an autoloadable handler class and register<br>`[Handler::class, 'onEvent']`. |
| Doing heavy or blocking work inside a handler | The handler runs inline with the action that raised the event, so slow work<br>blocks the user request and can time out or partially apply. | Do minimal work in the handler and offload heavy processing to an agent, a queue,<br>or a background job. |
| Throwing an exception to cancel an action | The event system expects an EventResult to decide whether to continue; an<br>uncaught throw escapes it and destabilises the whole dispatch. | Return an `\Bitrix\Main\EventResult` with the appropriate type (for example<br>`EventResult::ERROR`) to veto the action cleanly. |
