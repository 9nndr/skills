---
parent-skill: kernel-main-module
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix Kernel (main module)

## Recipe: Register Event D7

1. Get the manager with
`$em = \Bitrix\Main\EventManager::getInstance();` inside the module `init.php`.
   - Verify: `$em` is a non-null EventManager instance.
2. Register with
`$em->addEventHandler('main', 'OnAfterUserLogin', [MyHandler::class, 'onLogin']);`
pointing at a static method.
   - Verify: The handler appears in the event map and fires on login.
3. In the handler, accept a `\Bitrix\Main\Event $event` and read parameters with
`$event->getParameter('USER');` instead of relying on positional arguments.
   - Verify: The handler reads its payload from the Event object, not global state.

## Recipe: Read Request D7

1. Ensure the kernel is bootstrapped, then get the app with
`$app = \Bitrix\Main\Application::getInstance();`.
   - Verify: `$app` is a non-null Application instance.
2. Get the request via `$request = $app->getContext()->getRequest();` and read a
value with `$request->getQuery('id')`, treating it as untrusted.
   - Verify: `$request->getQuery('id')` returns the query value without touching $_GET.
3. Validate the raw value at the boundary (e.g. cast to int and reject non-positive
ids) before passing it into domain or ORM calls.
   - Verify: Invalid input is rejected before any query runs.
