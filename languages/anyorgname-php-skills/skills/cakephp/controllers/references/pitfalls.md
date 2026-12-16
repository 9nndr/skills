---
parent-skill: controllers
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: CakePHP Controllers

## getData returns null for absent keys

`$this->request->getData('missing')` returns null when the key is absent, so passing it straight into strict logic causes type errors.

**Why:** Assuming the field is always present leads to null reaching code that expects a string or array, throwing at runtime.

**Fix:** Provide a default (`getData('field', '')`) or validate presence via marshalling before use.

## Forgetting to return the redirect response

Calling `$this->redirect(...)` without returning it lets execution continue and the action still tries to render a view.

**Why:** The redirect Response is only sent when the action returns it; otherwise CakePHP proceeds to render, causing errors or double output.

**Fix:** Always `return $this->redirect(...)` (and return early) so no further action code runs.

## Public helper methods become routable actions

Any public method on a controller is dispatchable as an action, so a public helper can be reached via a crafted URL.

**Why:** Exposing internal helpers as actions can leak behavior or bypass expected entry points.

**Fix:** Make non-action helpers `protected`/`private`, or restrict routing so only intended actions are reachable.
