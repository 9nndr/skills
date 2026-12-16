---
name: code-review
description: Review Flutter/Dart changes for correctness, rebuild cost, design-system compliance, accessibility, and test coverage — where every finding must be reproducible. Use when reviewing a diff, a PR, or a branch of Flutter code, or when asked to check work before merge.
allowed-tools: Bash, Read, Grep, Glob
---

# code-review — every finding reproduces, or it isn't reported

The failure mode of AI review is the plausible-sounding finding that isn't real. It costs the author
more time than no review at all, and after a few of them nobody reads the review.

> **Hard rule: every finding cites `file:line` and names the command, test, or measurement that
> demonstrates it.** If you cannot produce that, you have a suspicion. Either verify it or drop it.

## Process

1. **Read the profile.** Review against the project's conventions, not FlutterYard's preferences.
   A Bloc project using Bloc is not a finding.
2. **Get the diff** — `git diff <base>...HEAD`. Review what changed, plus enough context to judge it.
3. **Run the tools before reading the code.** They find the mechanical issues for free, and they give
   you the reproductions you need:
   ```bash
   dart analyze
   dart format --output=none --set-exit-if-changed .
   flutter test
   dart run ${CLAUDE_PLUGIN_ROOT}/skills/architecture/scripts/check_layers.dart lib
   ```
4. **Then review what tools can't see.**

## What to look for (in priority order)

### Correctness
- `BuildContext` used after an `await` without a `mounted` check. (The analyzer catches most; the
  ones in callbacks it doesn't.)
- Unawaited futures that matter — fire-and-forget writes, un-awaited navigation.
- Missing `dispose()` on controllers, subscriptions, timers, focus nodes.
- Null/empty/error paths that exist in the data but not in the UI.
- `late` fields that can be read before assignment.
- State that can represent contradictory conditions (`isLoading` + `error` both set).

### Design system
- Literal `Color`, `EdgeInsets` numbers, `fontSize`, `BorderRadius.circular(n)` in widget code.
  Reproduce with grep; cite the token that should have been used.

### Rebuild cost
- `Widget _buildX()` methods instead of widget classes.
- Missing `const` on static subtrees.
- Watching a whole object where a `select` would do.

### Accessibility & i18n
- Interactive elements with no `Semantics` label/identifier.
- `left`/`right` instead of `start`/`end` in an app that ships RTL.
- Fixed heights that overflow at text scale 2.0.
- Hardcoded user-facing strings in a localised app.

### Verification gaps — usually the most valuable findings
- **New widget with no Widgetbook story.** Gate 1 not met.
- **New animation/interaction with no Maestro verification.** Gate 3 not met.
- Goldens regenerated with no stated reason in the PR — this is a red flag, always call it out.
- Bug fix with no regression test.

## Output

Ranked most-severe first. For each:

```
lib/features/cart/presentation/cart_sheet.dart:84   [correctness]
  `context.read` after `await _repo.submit()` with no mounted check — the sheet can be
  disposed mid-request; this throws on a slow network.
  Repro: dart analyze → use_build_context_synchronously at 84:7

lib/features/cart/presentation/cart_sheet.dart:31   [design-system]
  Hardcoded Color(0xFF2F6BFF). Should be `context.colors.brandPrimary` (#2F6BFF).
  Repro: grep -n "Color(0x" lib/features/cart/presentation/cart_sheet.dart

lib/features/cart/presentation/quantity_stepper.dart  [verification-gap]
  New public widget, no story. Gate 1 not met — no golden or a11y coverage for
  its 4 states.
  Repro: find . -name "quantity_stepper.stories.dart" → no results
```

Then the gate summary:

```
Gate 0  PASS  analyze clean
Gate 1  FAIL  1 widget without a story
Gate 3  N/A   no motion in this diff
Gate 4  PASS  38 tests green; changed-file coverage 84%
Layers  PASS
```

## Boundaries

- **Do not review your own build work.** If you wrote the code in this session, you are the author.
  Say so and ask for an independent pass — self-review defeats the purpose.
- Do not fix while reviewing unless asked. Findings and edits in one pass are unreviewable.
- Style the formatter already owns is not a finding.
- Say when the diff is fine. A review that manufactures findings to look thorough trains people to
  ignore reviews.
