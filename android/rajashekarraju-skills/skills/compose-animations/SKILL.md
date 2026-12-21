---
name: compose-animations
description: "Use when choosing Compose motion APIs, coordinating transitions or fixing interruptions, gesture handoff and exit behavior. Static layout or general coroutine debugging is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose animations

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/motion.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. List start, target, interruption and removal states. Identify focus, hit testing and semantics
   during exit. Check the approved product motion tokens.
2. Choose value animation, coordinated transition, visibility, content replacement or gesture
   control based on lifetime. Identify which work survives cancellation.
3. Keep business completion independent of animation completion. Avoid a frame-by-frame round trip
   through a ViewModel. Respect reduced motion.

## Evidence

Use a controlled animation clock for mid-flight reversal and completion. Check rapid taps, disabled
animation, input and semantics after exit.
