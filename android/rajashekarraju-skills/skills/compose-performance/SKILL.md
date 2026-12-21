---
name: compose-performance
description: "Use when diagnosing jank, unnecessary recomposition, expensive layout or drawing, or a suspected stability regression. A request to build a static component without performance concerns is outside this skill."
license: Apache-2.0
metadata:
    author: Raj
---

# Compose performance

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/compose/performance.md) relative to the real directory of
this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

## Procedure

1. Define a repeatable interaction and user-visible symptom. Record build, device, workload,
   compiler mode and baseline evidence.
2. Trace the first changing read through composition, measure, placement and drawing. Check for
   backwards writes, stale caches and genuine data changes.
3. Change one verified cause. Move only a visual read to a later phase. Validate equality and
   mutation contracts before considering stability annotations.

## Evidence

Repeat the same workload and compare distributions. Confirm correct updates and semantics. Report
unmeasured risks as hypotheses, including when no change is warranted.
