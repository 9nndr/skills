---
parent-skill: routing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Routing

## Generating a URL without a required parameter

Calling `generateUrl('user_show')` for a route with an `{id}` placeholder and no
default throws `MissingMandatoryParametersException`.

**Why:** The URL generator needs a value for every non-optional placeholder; omitting one
cannot produce a valid path.

**Fix:** Pass all required parameters as the second argument, e.g.
`generateUrl('user_show', ['id' => $user->getId()])`, or give the placeholder a
route default.

## Unconstrained parameter matches unexpected input

A placeholder without `requirements` matches any non-slash string, so `/users/{id}`
happily accepts `/users/abc` and the controller receives a non-numeric id.

**Why:** Symfony placeholders default to `[^/]+`, so without a constraint the route matches
values the action was never meant to handle.

**Fix:** Add a `requirements` regex (e.g. `['id' => '\d+']`) or a typed parameter converter
so the router rejects input that does not fit before the controller runs.

## A dynamic route shadows a more specific one

Declaring `/users/{id}` before `/users/new` makes the router match `new` as an
`{id}` value, so the specific action is never reached.

**Why:** The router matches the first route whose pattern fits, so a greedy placeholder
declared earlier captures paths intended for a later literal route.

**Fix:** Order literal routes before dynamic ones, or add a `requirements` constraint such
as `['id' => '\d+']` so the placeholder cannot match the literal segment.
