---
name: compose-focus-navigation
description: "Use when fixing keyboard, D-pad, remote or hardware Tab movement, focus restoration or focus traps in Compose. Application route stack design without a focus issue is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose focus navigation

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/focus.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. Reproduce with the affected input method. Record the starting element, direction, expected
   target, actual target and scroll position.
2. Map default traversal first. Check hidden elements, overlays, grouping, lazy disposal, RTL and
   back navigation. Separate keyboard focus from accessibility focus.
3. Change only failing edges. Request focus after the target exists and only on a transition that
   warrants it. Provide a fallback when the previous item disappears.

## Evidence

Drive actual key events in both directions. Verify activation, dismissal and return after removal.
Record which device inputs remain untested.
