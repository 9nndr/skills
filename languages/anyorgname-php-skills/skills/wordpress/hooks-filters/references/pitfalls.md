---
parent-skill: hooks-filters
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress Filter Hooks

## Echoing from a filter instead of returning

Using `echo` inside a filter (for example on `the_content`) prints the output too
early and returns null, so the content appears in the wrong place and is then blanked.

**Why:** Filters are collected and returned by the caller, so echoing bypasses that flow and corrupts both placement and the returned value.

**Fix:** Build the string and `return` it; reserve `echo` for action callbacks like `wp_footer`.

## Filter callback forgets to return the value

A filter callback that modifies `$value` but forgets a `return` statement (or
returns only in one branch) hands back null.

**Why:** The returned value replaces the filtered value, so a missing return blanks the title, content, or option for everyone downstream.

**Fix:** Ensure every code path returns a value — the modified one where it applies and the
original `$value` otherwise.

## Infinite recursion re-triggering the same filter

Calling a function inside a filter that re-applies the same filter — for example
calling `apply_filters('the_content', ...)` or a helper that does — recurses
until the request crashes.

**Why:** Each nested apply re-enters the same callback, so without a guard the stack grows until PHP hits its memory or nesting limit.

**Fix:** Remove the callback before the nested call and re-add it after, or use a static
re-entrancy guard flag so the callback runs only once per pass.

## Assuming the incoming value's type

Treating a filtered value as a known type without checking (calling string
functions on it) breaks when an earlier callback returned a different type or
false.

**Why:** Some core filters legitimately pass false or mixed types, and other plugins may have altered the value before your callback runs.

**Fix:** Type-check the incoming value (`is_array`, `is_string`) and return it unchanged
when it is not the shape you handle.
