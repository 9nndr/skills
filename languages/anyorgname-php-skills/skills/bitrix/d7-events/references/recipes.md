---
parent-skill: d7-events
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix D7 Events

## Recipe: Register Module Handler

1. Put the handler in an autoloadable class with a static method, e.g.
`Vendor\Module\EventHandlers::onIblockElementUpdate(\Bitrix\Main\Event $event)`.
   - Verify: The handler class autoloads and its static method is callable.
2. In the module `include.php` call
`EventManager::getInstance()->addEventHandler('iblock', 'OnAfterIBlockElementUpdate', [Handler::class, 'onIblockElementUpdate'], false, $sort)`.
   - Verify: A fresh request fires the handler without any page-level registration.
3. Inside the handler, read `$event->getParameter('...')`, validate and cast it, do
minimal work, and return an `EventResult` when you need to veto or extend the action.
   - Verify: Invalid input is rejected and a veto returns EventResult::ERROR, not an exception.

## Recipe: Send Custom Event

1. Build the event with
`$event = new \Bitrix\Main\Event('vendor.module', 'OnSomethingHappened', $params);`
and call `$event->send();` at the extension point.
   - Verify: Handlers registered for that module and event id are invoked.
2. Iterate `$event->getResults()` and, if any `EventResult` has type
`EventResult::ERROR`, treat the action as vetoed and stop.
   - Verify: A handler returning EventResult::ERROR halts the caller's action.
