---
name: state-management
description: Design and review Flutter state management — Riverpod, Bloc, or whatever the project already uses — including provider/bloc structure, rebuild scope, async state modelling, and testability. Use when adding state to a feature, when a widget rebuilds too much, when async loading/error states are handled ad hoc, or when reviewing state code.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# state-management — follow the project, get the invariants right

Read `state:` in `.flutteryard/profile.md` and **use what the project uses.** The invariants below
matter far more than the library, and they apply to all of them.

## The invariants

### 1. Model async state as one type, never as three fields
```dart
// No: three fields that can contradict each other.
bool isLoading; String? error; List<Order>? orders;

// Yes: states that cannot lie.
sealed class OrdersState {}          // or AsyncValue<List<Order>> in Riverpod
```
`isLoading: true` alongside a non-null `error` is a bug the type system should have made impossible.
Every "spinner stuck forever" bug traces back to this.

### 2. Rebuild the smallest subtree that changed
- Riverpod: `ref.watch(p.select((s) => s.field))`, not `ref.watch(p)`.
- Bloc: `BlocSelector`, or `buildWhen`.
- Never wrap a whole screen in one consumer and call it done.
- Extract static subtrees into `const` widgets so they're excluded from the rebuild entirely.

### 3. UI holds no business logic
Widgets read state and emit intents. A widget that computes a discount, validates a form rule, or
decides retry policy has taken work that belongs in domain — where it can be tested in milliseconds
without a `WidgetTester`.

### 4. Dispose everything
Controllers, subscriptions, timers, focus nodes. `autoDispose` in Riverpod is usually right; when it
isn't, say why in a comment.

### 5. State is testable without a widget
If testing a state change requires pumping a widget, the logic is in the wrong place.

## Riverpod notes

- Prefer code generation (`@riverpod`) if `codegen` in the profile includes `riverpod_generator` —
  consistency beats preference.
- `ref.watch` in `build`; `ref.read` in callbacks. Watching in a callback is a bug that manifests as a
  stale value much later.
- `ref.listen` for side effects (snackbars, navigation) — never navigate from inside `build`.
- `AsyncValue.guard` for error capture; `.when` for exhaustive UI handling.
- Enable `riverpod_lint`. It catches most of the above mechanically.

## Bloc notes

- Events are past-tense facts (`CheckoutSubmitted`), states are nouns (`CheckoutInProgress`).
- Sealed/`freezed` state classes so `switch` is exhaustive.
- `emit.forEach` / `emit.onEach` for streams; never subscribe and emit manually without cancellation.
- One bloc per feature-scoped concern. A bloc with 20 events is a feature that needs splitting.
- `bloc_test` for behaviour; `blocTest` asserts the emitted state sequence, which is the real contract.

## Verification gate

Gate 0 + Gate 4, plus the state-specific one:

```bash
dart analyze                  # riverpod_lint / bloc lints via custom_lint
flutter test
```

**Prove the rebuild scope with a test**, not by asserting it:

```dart
var buildCount = 0;
// ... pump, change an unrelated field, pump again
expect(buildCount, 1);   // the widget must NOT have rebuilt
```

That test is the difference between "I used select" and "select is actually working".

For anything user-visible, Gate 1 still applies — loading, error, and empty states each need a
Widgetbook scenario and a golden.
