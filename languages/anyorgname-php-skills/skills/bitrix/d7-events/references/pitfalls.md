---
parent-skill: d7-events
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/d7-events/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix D7 Events

## Duplicate registration makes a handler run twice

Registering the same handler from both `include.php` and page code (or twice on
install) makes it run more than once per event, duplicating side effects.

**Why:** Each addEventHandler call adds another entry; the event system does not deduplicate.

**Fix:** Register each handler in exactly one place — the module `include.php` — and remove
any redundant page-level or installer registrations.

## Handler never fires because registration ran too late

A handler registered after the event has already been sent — for example in page
code that runs later than the module event — silently never fires.

**Why:** addEventHandler only affects events sent after registration, not ones already dispatched.

**Fix:** Register the handler early, from the module's `include.php`, so it is in place
before the event is raised.

## Wrong handler signature for a D7 vs legacy event

Writing a handler that expects positional arguments for a D7 event sent via
`Event::send()` (or vice versa) receives the wrong arguments and misbehaves
without an obvious error.

**Why:** D7 events pass one Event object while legacy events pass positional arguments.

**Fix:** Check how the specific event is fired and match the signature — accept a single
`\Bitrix\Main\Event` for D7 events, positional parameters for legacy ones.
