---
parent-skill: kernel-main-module
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/kernel-main-module/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix Kernel (main module)

## Time-critical agent drifts under low traffic

A hit-based agent runs only when a page is requested, so on a low-traffic site a
"every 5 minutes" agent can fire hours late.

**Why:** Agents without cron are scheduled by page hits, not by wall-clock time.

**Fix:** Run agents from OS cron with `define('BX_CRONTAB', true)` for time-critical jobs
so execution no longer depends on incoming traffic.

## Accessing Application before the kernel is bootstrapped

Calling `Application::getInstance()` in a script that has not required
`bitrix/modules/main/include/prolog_before.php` returns an uninitialized kernel.

**Why:** The Application singleton and Context are only populated after the prolog bootstraps them.

**Fix:** Bootstrap the kernel (prolog for web, or the documented CLI bootstrap with
`define('NO_KEEP_STATISTIC', true)` and the agent/cron entry) before touching services.

## Trusting raw superglobals in kernel code

Reading `$_REQUEST` directly bypasses the kernel Request, so values are neither
normalized nor easy to validate or mock, and can carry unfiltered input.

**Why:** Scattered superglobal access hides the input boundary and invites injection and test gaps.

**Fix:** Read through `Context::getRequest()` accessors and validate the value at the
boundary before it reaches domain logic.

## Using module classes before including the module

Calling a module class (e.g. `\Bitrix\Iblock\ElementTable`) before
`Loader::includeModule()` succeeds throws a fatal "class not found".

**Why:** Autoloading for a module is only wired up after the module is included.

**Fix:** Include the module first and check the boolean result; only then reference its
classes, returning a handled error if inclusion fails.
