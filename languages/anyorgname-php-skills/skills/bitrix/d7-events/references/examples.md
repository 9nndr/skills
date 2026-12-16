---
parent-skill: d7-events
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Register a D7 event handler and veto with an EventResult

_A module must react to iblock element updates on every request, run before other
handlers, validate the element id from the event, and be able to veto the change._

## GOOD

```php version=8.2
// include.php — registered once, on every request the module is active for
use Bitrix\Main\EventManager;
use Vendor\Module\EventHandlers;

EventManager::getInstance()->addEventHandler(
    'iblock',
    'OnBeforeIBlockElementUpdate',
    [EventHandlers::class, 'onBeforeUpdate'],
    false, // not a system-wide unique handler
    50     // sort: lower runs earlier
);

// EventHandlers.php
namespace Vendor\Module;

use Bitrix\Main\Event;
use Bitrix\Main\EventResult;

final class EventHandlers
{
    public static function onBeforeUpdate(Event $event): EventResult
    {
        $fields = $event->getParameter('fields');
        $id = (int) ($fields['ID'] ?? 0); // event params are untrusted
        if ($id <= 0) {
            return new EventResult(EventResult::ERROR, ['message' => 'Bad id']);
        }
        return new EventResult(EventResult::SUCCESS);
    }
}
```

## Edge Cases

### One-off runtime hook for a single script

_When: Only the current request needs the handler_

```php version=8.2
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'main', 'OnAfterEpilog', [Debug::class, 'dump']
);
```

### Legacy handler being patched, not rewritten

_When: Fixing a bug in an old handler registration_

```php version=8.2
// Keep the legacy call; just correct the module/event id locally.
AddEventHandler('iblock', 'OnBeforeIBlockElementUpdate', ['MyLegacy', 'handle']);
```

## BAD

```php version=8.2
// Closure in include.php, no sort, throws to cancel, trusts input
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'iblock', 'OnBeforeIBlockElementUpdate',
    function ($event) {
        $id = $event->getParameter('fields')['ID'];
        if (!$id) { throw new \Exception('bad'); } // throwing to veto breaks dispatch
    }
);
```

## WHY

The good path registers an autoloadable static handler from include.php with an
explicit sort, treats the event parameters as untrusted (casting and checking the
id), and vetoes cleanly by returning an EventResult. The bad path registers an
inline closure (eagerly loaded, untestable), sets no sort, trusts the raw
parameter, and throws to cancel — which bypasses the event protocol and can abort
unrelated handlers. The legacy edge case keeps AddEventHandler when only patching
old code.
