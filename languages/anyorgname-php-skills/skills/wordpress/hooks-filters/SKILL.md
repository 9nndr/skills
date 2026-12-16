---
name: hooks-filters
description: >-
  Transform values in WordPress with filter hooks — add_filter and apply_filters, always returning
  the value, priority and accepted args, how filters differ from actions, common core filters like
  the_content, and defining custom filters. Use when the user needs to override a WordPress setting,
  query, or flag exposed as a filter (for example pre_option_*, posts_per_page, or upload_mimes);
  the user wants to let other code override a value in their plugin or theme via apply_filters; the
  user wants to change a value WordPress exposes through a filter, such as the_content, the_title,
  or excerpt_length. Keywords: wordpress, hooks, filters, add_filter, apply_filters, the_content,
  priority, input.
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
    - filters
    - add_filter
    - apply_filters
    - the_content
    - priority
    - input
    - actions
    - cooperation
    - security
    - output
  related:
    - wordpress/hooks-actions
    - wordpress/plugin-structure
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# WordPress Filter Hooks

## When to use

- The user needs to override a WordPress setting, query, or flag exposed as a filter (for example pre_option_*, posts_per_page, or upload_mimes).
- The user wants to let other code override a value in their plugin or theme via apply_filters.
- The user wants to change a value WordPress exposes through a filter, such as the_content, the_title, or excerpt_length.

## When NOT to use

- Do not use a filter to perform a side effect such as sending mail or writing a file; use an action (add_action/do_action) instead.
- Do not wrap a value in apply_filters when it is fixed configuration only your code sets and no extensibility is wanted.

## Core guidance

- **Always return a value from a filter callback** — A filter callback must always return a value — the modified one when it applies,
and the original `$value` it received in every other branch.
- **Treat filtered content as untrusted and escape on output** — When a filter builds markup (for example on `the_content`), sanitize any input it
incorporates and rely on the appropriate escaping (`wp_kses_post`, `esc_html`,
`esc_attr`) before the value reaches the page.
- **Set priority and accepted_args on add_filter** — Use the third `add_filter` argument (priority) to order relative to other filters
and the fourth (`$accepted_args`) to receive the extra context arguments the
filter passes beyond the value.

## Quick recipe

1. Write a callback `function (string $content): string` that appends your markup and
returns the full string, escaping any dynamic data first. (verify: The callback returns the original content plus the addition, never null.)
2. Register with `add_filter('the_content', 'acme_append')`, and guard with
`is_singular()` and `in_the_loop()` so it only runs on the main post body. (verify: The addition appears at the end of single posts and not in feeds or widgets.)
3. Wrap your added text in `apply_filters('acme_append_text', $default)` so other
code can customize it, passing a sensible default as the second argument. (verify: With no listener the default text is used; adding a filter changes it.)

## Best practices

- When defining a filter with `apply_filters('acme_limit', $default, $context)`,
make the second argument the value used when no callback is attached, and pass
extra context as later arguments
- Return the same type the filter provides — a string filter returns a string, an
array filter returns an array — and do not assume the incoming value's type
without checking when other plugins may have altered it

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Overwriting the value and ignoring the incoming one | Discarding the incoming value stomps on changes other callbacks already made, breaking cooperative filtering. | Start from the passed `$value`, apply your change on top of it, and return the<br>result so earlier callbacks are preserved. |
| Performing side effects inside a filter | Filters can run multiple times or be short-circuited by other callbacks, so side effects there fire unpredictably or repeatedly. | Keep filters pure — transform and return the value — and move side effects into an<br>action callback. |
| Injecting unescaped data into a content filter | Content filters run on output for every post, so unescaped data becomes stored XSS delivered to every visitor. | Escape with the right function for the context (`esc_html`, `esc_attr`,<br>`wp_kses_post`) before returning the markup. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Echoing from a filter instead of returning** — Using `echo` inside a filter (for example on `the_content`) prints the output too
early and returns null, so the content appears in the wrong place and is then blanked. Fix: Build the string and `return` it; reserve `echo` for action callbacks like `wp_footer`.
2. **Filter callback forgets to return the value** — A filter callback that modifies `$value` but forgets a `return` statement (or
returns only in one branch) hands back null. Fix: Ensure every code path returns a value — the modified one where it applies and the
original `$value` otherwise.
3. **Infinite recursion re-triggering the same filter** — Calling a function inside a filter that re-applies the same filter — for example
calling `apply_filters('the_content', ...)` or a helper that does — recurses
until the request crashes. Fix: Remove the callback before the nested call and re-add it after, or use a static
re-entrancy guard flag so the callback runs only once per pass.
4. **Assuming the incoming value's type** — Treating a filtered value as a known type without checking (calling string
functions on it) breaks when an earlier callback returned a different type or
false. Fix: Type-check the incoming value (`is_array`, `is_string`) and return it unchanged
when it is not the shape you handle.

## Version notes

- **apply_filters_deprecated for renamed filters** (PHP >=7.4) — `add_filter`, `apply_filters`, `remove_filter`, and `apply_filters_deprecated()`
(for gracefully retiring a renamed filter) are stable across WordPress 6.x on
PHP 7.4–8.3.

## Security

- **Sanitize input and escape output inside filters** — Treat any data a filter incorporates (request parameters, post meta, options) as
untrusted: sanitize on the way in and escape with the context-appropriate function
(`esc_html`, `esc_attr`, `esc_url`, `wp_kses_post`) before returning markup.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/wordpress/hooks-filters.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [wordpress/hooks-actions](../../wordpress/hooks-actions/SKILL.md), [wordpress/plugin-structure](../../wordpress/plugin-structure/SKILL.md)  

<!-- graph-fragment: graph/fragments/wordpress/hooks-filters.yaml -->
