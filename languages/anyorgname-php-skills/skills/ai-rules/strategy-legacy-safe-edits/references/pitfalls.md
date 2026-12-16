---
parent-skill: strategy-legacy-safe-edits
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-legacy-safe-edits/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Legacy-Safe Edits

## A patch that cannot be cleanly reverted

Interleaving the fix with unrelated edits makes the patch impossible to revert
without losing other work.

**Why:** When a legacy edit misbehaves in production, an entangled patch cannot be rolled
back quickly.

**Fix:** Keep the fix self-contained so it maps to a single revertible patch.

## Modern syntax breaks the legacy runtime

Adding PHP 8-only syntax such as enums or constructor promotion to a PHP 7.4
legacy file causes a fatal parse error at runtime.

**Why:** The old interpreter cannot parse the newer construct, so the whole file fails to
load in production.

**Fix:** Use only constructs valid on the legacy runtime; confirm the minimum PHP version
before editing.

## Editing unrelated legacy while nearby

"Cleaning up" adjacent legacy code while fixing the target widens the change into
fragile, untested territory you were not asked to touch.

**Why:** Each extra legacy line touched is an untested behavior that can break with no
warning.

**Fix:** Restrict the edit to the exact lines the task requires and leave the rest of the
legacy file alone.
