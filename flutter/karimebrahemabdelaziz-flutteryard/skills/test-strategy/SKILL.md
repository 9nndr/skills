---
name: test-strategy
description: Decide what to test in a Flutter codebase and write those tests — unit, widget, golden, and integration — with the right balance and no redundancy. Use when adding test coverage, when asked how something should be tested, when tests are slow or flaky, or when coverage is low on code that matters.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# test-strategy — test what breaks, at the cheapest level that catches it

Coverage percentage is a weak signal. A 90%-covered app whose checkout logic is only exercised
through widget tests is worse tested than a 60%-covered one with the money paths unit-tested.

## The rule

**Push every test to the cheapest level that can catch the bug.**

| Level | Speed | Test here when | Don't |
|---|---|---|---|
| **Unit** (pure Dart) | ms | Business rules, mapping, validation, state transitions | — |
| **Widget** | ~100ms | A widget renders correctly from inputs; taps fire callbacks | Re-test domain rules through the UI |
| **Golden** | ~100ms | Visual appearance across states and modes | Test behaviour with a picture |
| **Integration** (`integration_test`) | seconds | The wiring is right end to end | Cover every branch here |
| **Maestro** (device) | seconds | Motion, gestures, real-device behaviour | Use for logic |

If a domain rule can only be verified by pumping a widget, the rule is in the wrong layer — that's an
architecture finding, not a testing one.

## What must be tested

1. **Money, auth, permissions, and data loss.** Non-negotiable, unit level, including edge cases.
2. **Every bug you fix.** A regression test is what makes the fix permanent.
3. **State machines** — every transition, including the invalid ones that should be rejected.
4. **Mapping/serialisation boundaries** — DTO ↔ entity, with a real payload fixture including nulls
   and missing keys. Backends send both.
5. **Every widget's states**, via Widgetbook stories + goldens (Gate 1).

## What not to test

- Generated code. `freezed`'s `copyWith` is not your bug.
- Framework behaviour. `Column` lays out children; Flutter tests that.
- Private methods directly. Test through the public surface, or make it public deliberately.
- Trivial getters, purely to move the coverage number.

## Writing them

- **Arrange–Act–Assert**, visibly separated.
- Test names state the behaviour: `'returns CartEmpty when the last item is removed'`. Not `'test1'`.
- One behaviour per test. A test asserting five things reports one failure and hides four.
- `mocktail`/`mockito` per the profile — mock the boundary you own (the repository interface), not
  every collaborator. Over-mocking produces tests that pass while the app is broken.
- Shared fixtures/builders instead of inline literals repeated across twenty tests.
- **No `await Future.delayed`.** Use `fakeAsync`, `pumpAndSettle`, or a controllable clock. A sleeping
  test is a flaky test.

## Verification gate

```bash
flutter test
flutter test --coverage
```

Gate 4 passes when tests are green **and coverage on the changed files did not drop.**
Total-project coverage is the wrong denominator — measure the diff.

```bash
# changed-file coverage, roughly
lcov --extract coverage/lcov.info $(git diff --name-only origin/main -- '*.dart' | tr '\n' ' ') \
  -o coverage/changed.info && genhtml coverage/changed.info -o coverage/html
```

Report honestly, including what you chose not to test and why:

```
Gate 4  PASS  38 tests (29 unit, 6 widget, 3 golden) — 1.9s
              changed-file coverage 84% (was 79%)
              Not covered: OrderRemoteSource retry backoff — needs a fake clock;
              filed as a follow-up rather than sleeping in a test.
```
