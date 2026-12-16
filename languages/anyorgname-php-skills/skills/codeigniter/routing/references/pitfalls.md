---
parent-skill: routing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CodeIgniter 4 Routing

## Auto-routing exposes every public method

With auto-routing enabled, every public controller method is reachable at a guessable URL.

**Why:** Internal or half-finished public methods become live endpoints an attacker can call.

**Fix:** Disable auto-routing (`setAutoRoute(false)`) and declare only the routes you intend to expose.

## Filter alias must be registered in Filters config

Referencing a filter by alias in a route fails silently if the alias is not registered in Config\Filters.

**Why:** An unregistered filter alias is ignored, so the intended auth or CSRF check never runs.

**Fix:** Register the alias in `Config\Filters::$aliases` before using it in a route or group.

## A broad route shadows more specific ones

Routes are matched top-down, so a greedy `(:any)` route declared first swallows later specific routes.

**Why:** The specific route never matches, and requests are silently dispatched to the wrong action.

**Fix:** Declare specific routes before catch-all patterns and keep `(:any)` last.
