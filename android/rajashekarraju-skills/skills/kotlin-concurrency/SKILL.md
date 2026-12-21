---
name: kotlin-concurrency
description: "Use when reviewing cancellation, stale callbacks, coroutine lifetimes, data races, or Flow and Channel delivery in Kotlin. UI styling alone is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Kotlin concurrency

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/kotlin/concurrency.md) relative to the real directory of
this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

## Procedure

1. Trace a single operation from start to terminal outcome. Name the job that can cancel it, its
   error observer and the owner of mutable state.
2. Compare producer and collector lifetimes. Walk through a subscriber gap, a slow consumer and
   cancellation just after receipt. Identify the first broken guarantee.
3. Preserve caller-owned suspension. For longer work, require a named owner and shutdown path.
   Change buffering only after establishing what can be lost.

## Evidence

Use a controlled scheduler or barriers to cancel mid-flight and complete A after B. Assert final
state and observable failures. Leave a correct suspend API alone.
