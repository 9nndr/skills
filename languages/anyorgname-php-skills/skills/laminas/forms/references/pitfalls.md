---
parent-skill: forms
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laminas Forms

## Csrf validation fails after the token TTL or a new session

A Csrf element rejects a submission when its token has expired (default short TTL) or the session was regenerated between render and submit.

**Why:** Long-lived form pages or a login-induced session change invalidate the stored token, so a genuine user hits a validation error.

**Fix:** Tune the Csrf element `timeout`, re-render the form (with a fresh token) on failure, and preserve the session across the render-submit cycle.

## Reading getData before isValid runs the filter

Calling `getData()` before `isValid()` returns unfiltered, unvalidated values (or throws in strict mode).

**Why:** The input filter only runs during validation, so early reads bypass every filter and validator.

**Fix:** Always order the calls as setData -> isValid -> getData, and branch on the boolean result.

## Required-by-default inputs reject legitimately empty fields

An input is required by default, so an optional field with no value fails validation until you mark it `required` false with `allow_empty` true.

**Why:** Forms silently reject valid submissions where an optional field was left blank, confusing users and developers.

**Fix:** In the input filter spec, set `required` to false and `allow_empty` to true for genuinely optional inputs.
