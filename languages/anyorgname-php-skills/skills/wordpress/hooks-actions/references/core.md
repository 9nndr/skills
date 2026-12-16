---
parent-skill: hooks-actions
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress Action Hooks

## Declare accepted_args to receive extra parameters

When a callback needs more than the first argument passed by `do_action`, set the
fourth `add_action` argument (`$accepted_args`) to the number of parameters the
callback declares.

**Why:** WordPress passes only as many arguments as `$accepted_args` allows, so a callback
expecting extra parameters receives null for them if the count is left at 1.

## Remove an action with the exact callback and priority

To detach a callback, call `remove_action` with the same hook name, the identical
callback reference, and the same priority it was added with.

**Why:** WordPress matches removals by callback identity and priority, so a mismatched
priority or a different closure instance leaves the action attached.
