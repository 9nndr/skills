---
parent-skill: d7-events
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix D7 Events

## Match the handler shape to how the event is sent

Handlers for D7 events sent via `Event::send()` receive one `Event` object; some
legacy/core events are still raised the old way and pass positional arguments —
write the handler signature to match how that specific event is fired.

**Why:** D7 and legacy events coexist, and a handler written for the wrong calling
convention receives the wrong arguments and silently misbehaves.

## Register module handlers from include.php, not inline

Register a module's event handlers in its `include.php` (loaded whenever the
module is included), pointing at a static handler class method, instead of
calling `addEventHandler` from page or component code.

**Why:** Registration in `include.php` runs consistently on every request the module is
active for, whereas inline registration is easy to miss or duplicate.

## Signal cancellation with an EventResult, not exceptions

To veto or alter an action from a D7 handler, return an
`\Bitrix\Main\EventResult` with the appropriate type (for example
`EventResult::ERROR`), rather than throwing an exception from the handler.

**Why:** The event system inspects the returned EventResult to decide whether to continue;
an uncaught exception bypasses that protocol and can break unrelated handlers.

## Set an explicit sort when order matters

When your handler must run before or after another for the same event, pass an
explicit `sort` value to `addEventHandler`; lower sort runs first, and the
default (100) leaves order undefined relative to other defaults.

**Why:** Relying on registration order is fragile; the sort argument is the only stable
way to order handlers of one event.

## Point handlers at a static method, not a closure

Register handlers as a `[Namespace\\Class::class, 'onEvent']` static callable, not
an inline closure, so the handler is autoloadable and does not run its class body
until the event fires.

**Why:** A static class-method callable is resolvable from `include.php` without loading
the handler's dependencies eagerly, and it stays serialisable and testable.
