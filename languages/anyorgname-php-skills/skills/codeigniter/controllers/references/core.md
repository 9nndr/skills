---
parent-skill: controllers
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: CodeIgniter 4 Controllers

## Use _remap only to override method routing intentionally

Add a `_remap($method, ...$params)` method only when you must intercept how a
controller dispatches to its actions; otherwise let the router call the method.

**Why:** `_remap()` overrides the default method-to-action mapping for every request to
that controller, so use it deliberately for gateways, not as routine wiring.

## Read input through the request service, not superglobals

Read input with `$this->request->getPost('key')`, `getGet()`, or `getVar()`
instead of touching `$_POST`, `$_GET`, or `$_REQUEST` directly.

**Why:** The request service normalizes and (with rules) filters input, and it is the
seam that filters and tests can substitute; raw superglobals bypass all of that.

## Keep controllers thin and delegate to models or services

Keep each action small: read input, call a model or service for domain work,
then return a response. Move persistence and business rules out of the controller.

**Why:** Thin controllers are easy to test and reuse; domain logic in models and libraries
can be unit-tested without booting the HTTP layer.
