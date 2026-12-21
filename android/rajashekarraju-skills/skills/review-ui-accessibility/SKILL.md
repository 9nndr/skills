---
name: review-ui-accessibility
description: "Use when auditing Compose screens for accessibility, touch targets, contrast, text scaling, RTL or screen reader behavior. Pure data-layer reviews is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Review UI accessibility

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/accessibility.md) relative to the real directory of
this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

## Procedure

1. Trace a complete task with touch, keyboard and assistive technology. Inventory actions, names,
   roles, state, reading order and feedback.
2. Inspect merged semantics, decorative imagery, nested clickable controls, clipping, contrast,
   focus and errors. Distinguish inferred failures from observed barriers.
3. Report impact, reproduction and smallest repair for each finding. Keep review-only requests
   read-only. Respect product language and design decisions.

## Evidence

For approved fixes repeat the task with large text, RTL and relevant assistive input. Distinguish
automated checks from actual TalkBack verification.
