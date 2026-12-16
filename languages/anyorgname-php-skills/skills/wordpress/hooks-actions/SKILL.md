---
name: hooks-actions
description: >-
  Run code at defined points in WordPress with action hooks — add_action and do_action, hook
  priority and accepted args, removing actions, common core actions like init and
  wp_enqueue_scripts, and firing your own custom actions. Use when the user wants to fire a custom
  extension point with do_action, or remove an action another plugin or the theme registered; the
  user needs to enqueue CSS or JS by hooking wp_enqueue_scripts or admin_enqueue_scripts; the user
  wants to run code when WordPress reaches a point such as init, wp_enqueue_scripts, or admin_menu.
  Keywords: wordpress, hooks, actions, add_action, do_action, priority, wp_enqueue_scripts, init.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: wordpress
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.3'
  tags:
    - wordpress
    - hooks
    - actions
    - add_action
    - do_action
    - priority
    - wp_enqueue_scripts
    - init
    - cron
    - filters
    - output
    - performance
  related:
    - wordpress/custom-post-types
    - wordpress/hooks-filters
    - wordpress/plugin-structure
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# WordPress Action Hooks

## When to use

- The user wants to fire a custom extension point with do_action, or remove an action another plugin or the theme registered.
- The user needs to enqueue CSS or JS by hooking wp_enqueue_scripts or admin_enqueue_scripts.
- The user wants to run code when WordPress reaches a point such as init, wp_enqueue_scripts, or admin_menu.

## When NOT to use

- Do not use plain action hooks to run something on a schedule; use WP-Cron (wp_schedule_event) which then fires its own action.
- Do not use an action when you must transform and return a value; use a filter (apply_filters/add_filter) instead.

## Core guidance

- **Define custom extension points with prefixed do_action** — Expose extension points in your own code by calling `do_action('acme_after_save',
$entity)` with a vendor-prefixed hook name and pass the relevant context as
arguments.
- **Use priority to order callbacks on the same hook** — Pass the third `add_action` argument (priority, default 10) to control order:
lower numbers run earlier, higher numbers run later, when several callbacks share
one hook.
- **Register on the earliest hook where your data is ready** — Attach a callback on the earliest action where the data it needs already exists —
`init` for registering things, `wp_enqueue_scripts` for front-end assets,
`admin_menu` for admin pages — not at file scope.

## Quick recipe

1. Write a function that calls `wp_enqueue_style()` and `wp_enqueue_script()` with a
handle, a URL from `plugins_url()`, dependencies, and a version string. (verify: The function references the correct asset URLs and declares its dependencies.)
2. Register the callback with `add_action('wp_enqueue_scripts', 'acme_enqueue')`
(use `admin_enqueue_scripts` for the admin area) so it runs at the enqueue point. (verify: The stylesheet and script appear in the page source with correct dependency order.)
3. Inside the callback, guard with conditionals (for example `is_singular('book')`)
so the assets load only on the pages that need them. (verify: The asset is absent on unrelated pages and present only where required.)

## Best practices

- When a callback needs more than the first argument passed by `do_action`, set the
fourth `add_action` argument (`$accepted_args`) to the number of parameters the
callback declares
- To detach a callback, call `remove_action` with the same hook name, the identical
callback reference, and the same priority it was added with

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Producing output at file scope instead of on a hook | File-scope output runs before headers are ready and outside the render lifecycle, causing "headers already sent" errors and misplaced output. | Hook the work onto the appropriate action — `wp_enqueue_scripts` for assets,<br>`wp_head`/`wp_footer` for markup, `init` for registration. |
| Doing heavy or conditional work on every init | init fires on every request, so unconditional heavy work there slows the whole site and admin-only logic runs where it is not needed. | Guard callbacks with context checks (`is_admin()`, `wp_doing_ajax()`) or hook the<br>more specific action (`admin_init`, `admin_menu`) so work runs only where required. |
| Returning a value from an action callback | do_action discards return values, so a callback that "returns" a modified result has no effect — this is what filters are for. | Use an action only for side effects; when you need to modify and return data,<br>switch to a filter with `apply_filters`/`add_filter`. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Enqueuing assets on every page unconditionally** — A `wp_enqueue_scripts` callback that enqueues its CSS and JS with no page
conditional loads those assets on every front-end request, even where they are
never used. Fix: Guard the enqueue with conditionals (for example `is_singular('book')` or a
shortcode check) so the assets load only on the pages that need them.
2. **Passing a called function instead of a callback** — Writing `add_action('init', my_setup())` calls `my_setup()` immediately and hooks
its return value, instead of registering the function as a callback. Fix: Pass the callable itself — `add_action('init', 'my_setup')` or
`add_action('init', [$this, 'setup'])` — with no parentheses.
3. **Registering a hook after it has already fired** — Calling `add_action` for a hook that has already run in the current request (for
example adding to `init` from a `template_redirect` callback) never executes. Fix: Register callbacks early — typically at file scope or on an earlier hook — so they
are attached before the target action runs.
4. **Extra callback parameters arrive as null** — A callback declaring several parameters but registered without raising
`$accepted_args` receives null for every argument past the first. Fix: Set the fourth `add_action` argument to the number of parameters the callback
needs, matching what `do_action` provides.
5. **Cannot remove an action added as an anonymous closure** — An action registered with an inline `function () {}` closure cannot be removed
later because `remove_action` has no reference to that exact closure instance. Fix: Attach callbacks that may need removal as named functions or `[$object, 'method']`
pairs, and remove them with the identical reference and priority.

## Version notes

- **current_action and do_action_ref_array availability** (PHP >=7.4) — `add_action`, `do_action`, `remove_action`, and helpers like `current_action()`,
`doing_action()`, and `do_action_ref_array()` are long-stable and present across
WordPress 6.x with PHP 7.4–8.3.

## Security

- **Check capability and nonce inside state-changing action callbacks** — In callbacks on request-driven actions (`admin_post_*`, `wp_ajax_*`, `save_post`),
verify a nonce and the current user's capability before mutating data, and escape
any output the callback prints.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/wordpress/hooks-actions.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [wordpress/custom-post-types](../../wordpress/custom-post-types/SKILL.md), [wordpress/hooks-filters](../../wordpress/hooks-filters/SKILL.md), [wordpress/plugin-structure](../../wordpress/plugin-structure/SKILL.md)  

<!-- graph-fragment: graph/fragments/wordpress/hooks-actions.yaml -->
