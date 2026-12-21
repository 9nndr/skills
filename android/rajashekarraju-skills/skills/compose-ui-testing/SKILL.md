---
name: compose-ui-testing
description: "Use when writing or repairing Compose UI tests, semantics selectors, interaction assertions, screenshots or synchronization. A Kotlin-only unit test is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose UI testing

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/testing/compose.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

## Procedure

1. State the behavior a user can observe and the smallest rendering or integration boundary that can
   prove it.
2. Supply deterministic state and a callback recorder. For platform behavior use the real route and
   controlled dependencies. Check the semantics tree before adding tags.
3. Drive user actions, synchronize with observable conditions and control the test clock where
   needed. Avoid arbitrary sleeps and production changes just for test convenience.

## Evidence

Prove the assertion would fail for a plausible defect. Check a negative case such as a disabled
action. Report runtime, variant and any device coverage gap.
