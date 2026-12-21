---
name: compose-state-and-effects
description: "Use when diagnosing lost actions, duplicate launches, incorrect Compose state ownership, restoration, or effect restarts. A pure color or spacing change is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose state and effects

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/state.md) relative to the real directory of this
file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the gap.

Consult [platform lifetimes and storage](../../guidelines/android/runtime.md) when Android
lifecycle, navigation, storage or platform interactions affect state ownership.

## Procedure

1. Identify each state writer and every reader. Separate displayed business facts from ephemeral
   interaction state.
2. Trace initial entry, key change, disposal, recreation and return from the platform. Decide which
   transitions should repeat work.
3. Use the smallest owner covering required readers. Key effects on restart inputs, keep current
   callbacks fresh and pair registrations with cleanup. Reconcile platform results.

## Evidence

Test a repeated tap, recreation while pending and failure to launch. Assert observable outcomes and
document residual loss or replay risk.
