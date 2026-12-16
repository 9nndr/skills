---
parent-skill: hooks-filters
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress Filter Hooks

## Pass a sensible default as the second apply_filters arg

When defining a filter with `apply_filters('acme_limit', $default, $context)`,
make the second argument the value used when no callback is attached, and pass
extra context as later arguments.

**Why:** With no listeners, `apply_filters` returns the default unchanged, so a correct
default keeps your code working out of the box while staying overridable.

## Preserve the value's type and shape

Return the same type the filter provides — a string filter returns a string, an
array filter returns an array — and do not assume the incoming value's type
without checking when other plugins may have altered it.

**Why:** Callers use the returned value directly, so changing its type (returning a string
where an array was expected) breaks core or downstream callbacks.
