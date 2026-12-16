---
parent-skill: controllers
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CodeIgniter 4 Controllers

## Request is not ready in the constructor

Reading `$this->request` inside a controller `__construct()` fails because the request is injected later.

**Why:** CodeIgniter wires request, response, and logger in `initController()`, which runs after the constructor.

**Fix:** Do setup that needs the request in `initController()` or the action, not in the constructor.

## Echoing output breaks status codes and filters

Calling `echo` in an action sends body bytes before CodeIgniter finalizes the response.

**Why:** Early output locks the HTTP status at 200 and lets after-filters and content negotiation silently misbehave.

**Fix:** Return `view(...)` or a response object; let CodeIgniter emit the body during finalization.

## Every public method is a routable endpoint

With auto-routing, any public controller method becomes a URL-reachable endpoint.

**Why:** Helper methods left public are callable by crafted URLs, exposing internal logic as unintended routes.

**Fix:** Mark helpers `protected`/`private`, or disable auto-routing and declare only intended routes explicitly.
