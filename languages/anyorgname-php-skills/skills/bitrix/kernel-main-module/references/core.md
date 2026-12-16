---
parent-skill: kernel-main-module
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix Kernel (main module)

## Choose agents for kernel-bound periodic work only

Use Bitrix agents (`CAgent::AddAgent`) for periodic tasks that must run inside a
bootstrapped kernel; move heavy or precisely-timed jobs to OS cron running an
agent script with `define('BX_CRONTAB', true)`.

**Why:** Hit-based agents fire on page requests and drift under low traffic, so
time-critical jobs need real cron with the crontab-mode bootstrap.

## Register events through EventManager for new handlers

Register new handlers with `EventManager::getInstance()->addEventHandler()` (or
the module `.php` event map) and keep legacy `RegisterModuleDependences` only for
old events that have no D7 counterpart.

**Why:** The D7 EventManager supports namespaced classes, `Event` objects, and result
collection, while the legacy registry passes positional arguments by convention.

## Always check the module inclusion result

Guard every `Loader::includeModule('iblock')` (or legacy
`CModule::IncludeModule`) with a check on its boolean return and bail early when
the module is missing.

**Why:** If the module is not installed the call returns false; using its classes anyway
raises a fatal "class not found" error instead of a graceful message.

## Resolve shared services through the service locator

Resolve shared services with `ServiceLocator::getInstance()->get('code')` and
register them in `.settings.php` instead of instantiating singletons by hand.

**Why:** The service locator centralizes wiring and lets you override a service in tests
or per environment without editing call sites.
