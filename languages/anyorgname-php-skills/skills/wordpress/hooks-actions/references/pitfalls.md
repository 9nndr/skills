---
parent-skill: hooks-actions
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress Action Hooks

## Enqueuing assets on every page unconditionally

A `wp_enqueue_scripts` callback that enqueues its CSS and JS with no page
conditional loads those assets on every front-end request, even where they are
never used.

**Why:** Every extra stylesheet and script adds bytes and a request to pages that do not
need them, slowing the whole site's load time.

**Fix:** Guard the enqueue with conditionals (for example `is_singular('book')` or a
shortcode check) so the assets load only on the pages that need them.

## Passing a called function instead of a callback

Writing `add_action('init', my_setup())` calls `my_setup()` immediately and hooks
its return value, instead of registering the function as a callback.

**Why:** The callback runs once at registration time and nothing is attached to the hook, so it never fires when the event occurs.

**Fix:** Pass the callable itself — `add_action('init', 'my_setup')` or
`add_action('init', [$this, 'setup'])` — with no parentheses.

## Registering a hook after it has already fired

Calling `add_action` for a hook that has already run in the current request (for
example adding to `init` from a `template_redirect` callback) never executes.

**Why:** WordPress only runs callbacks that were attached before the hook fired, so a late registration is silently skipped.

**Fix:** Register callbacks early — typically at file scope or on an earlier hook — so they
are attached before the target action runs.

## Extra callback parameters arrive as null

A callback declaring several parameters but registered without raising
`$accepted_args` receives null for every argument past the first.

**Why:** WordPress passes only $accepted_args parameters (default 1), so the callback silently loses the extra context.

**Fix:** Set the fourth `add_action` argument to the number of parameters the callback
needs, matching what `do_action` provides.

## Cannot remove an action added as an anonymous closure

An action registered with an inline `function () {}` closure cannot be removed
later because `remove_action` has no reference to that exact closure instance.

**Why:** WordPress identifies callbacks by reference, and each closure is a unique object, so there is no handle to detach it.

**Fix:** Attach callbacks that may need removal as named functions or `[$object, 'method']`
pairs, and remove them with the identical reference and priority.
