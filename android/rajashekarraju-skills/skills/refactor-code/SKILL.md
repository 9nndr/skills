---
name: refactor-code
description: "Use when simplifying existing code, moving responsibilities or removing duplication while preserving behavior. A request for review without edits is outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---

# Refactor code

Read the [working agreement](../../workflows/delivery.md)
and [focused guidance](../../guidelines/principles/architecture.md) relative to the real directory
of this file. Resolve a symlinked skill directory first. If a reference is inaccessible, report the
gap.

## Procedure

1. Name the maintainability problem and identify callers, contracts, side effects, persistence and
   concurrency order that must survive.
2. Characterize current behavior with existing or focused tests. Choose the smallest coherent
   extraction, merge or deletion that addresses the problem.
3. Apply one reversible step at a time. Preserve user edits. Pause for API changes, dependency
   changes or significant architectural redesign.

## Evidence

Compare observable results before and after, including errors and cancellation. Inspect exported
types and remove only obsolete paths within scope.
