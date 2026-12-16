---
name: widget-craft
description: Improve existing Flutter widget code — composition, const correctness, rebuild scope, directional layout, semantics, and removing hardcoded design values — while proving the refactor changed nothing visually. Use when asked to clean up, refactor, simplify, or optimise widget code, when a build method has grown too large, or when a widget rebuilds too often.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# widget-craft — refactor widgets provably, not hopefully

The gate here is unusual and it is the whole point:

> **Analyze clean AND goldens unchanged.** If the goldens shift, the refactor changed behaviour and
> is not a refactor.

That turns "make this cleaner" from a risky edit into a provably safe one.

## When this applies

- Cleanup/refactor/simplify requests on widget code.
- A `build` method that no longer fits on a screen.
- A widget rebuilding more than it should.

**Prerequisite:** the widget must have a Widgetbook story with goldens covering its states. If it
doesn't, write those **first** (`flutteryard:widgetbook`) and commit them before refactoring. Goldens
written after the change prove nothing.

## What to fix, in priority order

### 1. Hardcoded design values
Literal colours, spacing numbers, radii, font sizes → tokens from `.flutteryard/design-system.md`.
Highest value: it's what makes the design system actually hold.

### 2. Rebuild scope
- `const` constructors everywhere possible — the cheapest optimisation in Flutter.
- Extract subtrees that don't depend on the changing state into `const` widgets or the `child:` of an
  `AnimatedBuilder`/`Consumer`.
- **Extract widgets into classes, not into `Widget _buildX()` methods.** A method-returning-widget
  rebuilds with its parent every time and can never be `const`. This is the single most common
  Flutter performance mistake.
- Narrow the listening scope: `select`/`context.select` instead of watching a whole object.

### 3. Composition
Split a large `build` into named widget classes. Each should be nameable in a few words — if you
can't name it, the split is in the wrong place.

**One widget per file.** Every widget class gets its own file, private ones included — enforced by
`widget-structure.sh` on every write.

The consequence is worth stating plainly, because it surprises people: Dart privacy is
*library*-scoped, so a `_CardHeader` alone in its own file cannot be seen by the widget that used
it. Extracted sub-widgets therefore become **public**, and a public widget is a catalogue entry —
each one needs its own story and goldens. That is the cost, and it is the point: a widget nobody can
render in isolation is a widget nobody has verified.

### 4. Directionality
`EdgeInsetsDirectional`, `AlignmentDirectional`, `start`/`end`. Every `left`/`right` in a project that
ships RTL is a latent bug.

### 5. Semantics
Labels and identifiers on interactive elements. Makes a11y matchers pass and makes the widget
reachable from Maestro.

### 6. Dispose discipline
Controllers, focus nodes, animation controllers, stream subscriptions. The lint baseline makes
`close_sinks`/`cancel_subscriptions` errors; make sure they're actually enabled.

## What NOT to do

- **Do not change behaviour while refactoring.** If you find a bug, report it separately and let the
  user decide. A refactor that also fixes a bug is impossible to review and impossible to revert.
- Do not rename public API without asking — it ripples through call sites and tests.
- Do not regenerate goldens to make them green. See below.

## Verification gate

Gate 0 + Gate 1, with a specific reading:

```bash
dart analyze
flutter test        # goldens must be UNCHANGED
```

**A golden diff is a finding, not a chore.** It means either:
- the refactor changed rendering → the refactor is wrong, fix the code; or
- the change was intentional and desirable → then it isn't a refactor, so say so explicitly, show the
  user the diff, and get agreement before running `--update-goldens`.

Report:

```
Refactor: CheckoutSummary (214 → 3 widgets, 68 lines)
  const constructors: 4 added   ·  _buildRow() methods → 2 widget classes
  hardcoded values: 7 → 0       ·  left/right → directional: 5
Gate 0  PASS  analyze clean
Gate 1  PASS  12 goldens unchanged, 4 a11y matchers pass  ← behaviour preserved
```
