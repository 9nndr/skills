---
name: code-quality-review
description: Writing and reviewing Dart/Flutter code — naming, file and import layout, widget structure, null safety and async rules, modern Dart 3 features, comments, flutter_lints and the Semgrep project rules, logging, choosing packages, and a step-by-step review process with the issues most often caught. Use when writing any code, reviewing a change or pull request, fixing analyzer warnings, or deciding whether to add a dependency.
---

# Code quality and review

Good code means: a newcomer can find it, read it once and understand it, and change it
without breaking something far away. Every rule below serves that.

## 1. Naming

| Thing | Style | Good | Avoid |
|---|---|---|---|
| Types, enums, extensions | `UpperCamelCase` | `BookmarksViewModel`, `AdFormat` | `bookmarksVM`, `Ad_Format` |
| Members, variables, params | `lowerCamelCase` | `isBookmarked`, `fetchStories()` | `flag`, `data2`, `doIt()` |
| Files, folders | `snake_case` | `story_card.dart` | `StoryCard.dart` |
| Private | leading `_` | `_loadGeneration` | — |
| Booleans | read as a yes/no question | `hasSeenAppTour`, `canEmbed` | `tour`, `embedStatus` |

- Name things for what they **are or do**, not how they are built: `registerPostSwipe()` not
  `incrementCounterAndMaybeReturnAd()`.
- File name = main class name in `snake_case`. Suffixes tell the layer: `…_viewmodel.dart`,
  `…_state.dart`, `…_usecase.dart`, `…_repository_impl.dart`, `…_data_source.dart`,
  `…_model.dart`, `…_page.dart`.
- Avoid abbreviations except well-known ones (`id`, `url`, `api`, `ui`).

## 2. Files and imports

- One public class per file. Exceptions: a sealed state family (`home_state.dart`), and a tiny
  private helper used only by that file (e.g. a `CustomPainter`).
- Use `package:` imports across folders; relative imports only for siblings in the same layer.
- No unused imports (the analyzer flags them). Don't import a whole feature to use one constant —
  move the constant to where both can reach it.
- Keep files focused: if a widget file passes ~300 lines, extract sub-widgets into `widgets/`.

## 3. Widgets

- **`build` must be cheap and side-effect free.** No network calls, no `emit`, no navigation,
  no starting timers in `build`.
- Prefer small `StatelessWidget`s over helper methods returning widgets — they rebuild
  independently and show up in the inspector.
- `const` constructors and `const` widgets wherever possible.
- Pass only the data a widget needs (`title`, `onTap`), not a whole ViewModel.
- Stateful widgets: create controllers in `initState`, dispose them in `dispose`, and check
  `mounted` after every `await` before using `context` or `setState`.

```dart
// Good
Future<void> _open() async {
  final opened = await safeLinks.open(url);
  if (!mounted) return;
  if (!opened) _showError();
}
```

## 4. Null safety and types

- Don't use `!` unless the value is provably non-null right there; prefer `?.`, `??`, or an early
  `return`.
- DTOs: every field nullable; **entities**: non-null with defaults applied in `toEntity()`.
- Give public APIs explicit types; let `final x = …` infer locals.
- No `dynamic` outside JSON parsing; parse JSON with shared lenient reader helpers.

## 5. Async and errors

- `async`/`await` over raw `then` chains. Never leave a `Future` silently un-awaited — use
  `unawaited(...)` when it's intentional.
- Data sources **throw**; repositories **catch** and return `Either<Failure, T>`; ViewModels
  `fold` the result into state. Don't catch and ignore errors in the middle.
- Every `catch` either handles the error meaningfully or reports it (crash reporting). Empty
  `catch (_) {}` only with a one-line reason.
- Cancel timers, stream subscriptions and debounce timers in `close()` / `dispose()`.

## 6. Modern Dart 3

```dart
// Sealed state + exhaustive switch: the compiler tells you when a state isn't handled.
return switch (state) {
  FeedLoading() => const FeedSkeleton(),
  FeedError() => ErrorView(onRetry: retry),
  FeedLoaded(:final items) => FeedList(items: items),
};

// Records for small multi-value returns, patterns to unpack them.
final (start, end) = axis == Axis.horizontal ? (left, right) : (top, bottom);
```

- Use `switch` expressions instead of long `if/else` chains on types or enums.
- Use `final class` / `abstract interface class` to state intent for data sources and repositories.

## 7. Comments

Comment only what the code **can't** say: a hidden constraint, a workaround, a "why".

```dart
// Good — explains a non-obvious reason
// Skips canLaunchUrl: on Android 11+ it returns false without <queries>.

// Bad — repeats the code
// Set loading to true
emit(state.copyWith(isLoading: true));
```

- Doc comments (`///`) on public classes and methods whose purpose isn't obvious from the name.
- Keep comments short and out of the way; never more comment than code. Delete comments that no
  longer match the code.

## 8. Static analysis

- `flutter analyze` must report **no issues** (`flutter_lints` via `analysis_options.yaml`). Fix
  warnings; don't silence them with `// ignore:` unless there's a written reason.
- Project Semgrep rules (if the repo has them) block pushes:

| Rule | Because | Do instead |
|---|---|---|
| `no-print` | leaks to device logs in release | `kDebugMode` log or crash reporting |
| `no-hardcoded-colors` | breaks dark/light mode | theme palette / `colorScheme` |
| `no-hardcoded-text` | breaks other languages | `AppLocalizations` |
| `no-inline-asset-paths` | typos fail at runtime | asset-path constants |
| `no-canlaunch-check` | false negatives on Android 11+ | a safe link helper |
| `no-cleartext-http`, `no-trust-all-certificates` | security | HTTPS, default certificate checks |
| `no-buildcontext-in-viewmodel` | ViewModels must be UI-free | return a value, let the View act |
| `no-service-lookup-in-widgets` | hidden dependencies | constructor / `BlocProvider` |

A real false positive gets `// nosemgrep: <rule-id>` **with the reason** on the same line.

## 9. Logging

- No `print`. Debug-only output behind `kDebugMode`.
- Anything useful in production goes to crash reporting (a small wrapper around `log` / `recordError`).
- Never log tokens, passwords, device ids or other personal data.

## 10. Packages

Prefer what Flutter/Dart already provide. Before proposing a package, check: it is maintained,
supports Android and iOS, has a compatible licence, and doesn't add native code without good reason
(native code means a store release, not a patch). Recommend one option and **ask before adding it**.

## 11. Reviewing a change — step by step

1. **Understand the goal.** Read the request or issue; know what "done" looks like for the user.
2. **Read the whole diff**, then the code around it (callers, the ViewModel, the state).
3. **Run the checks:** `flutter analyze`, `flutter test`, Semgrep.
4. **Walk the checklist** below, noting each finding with file:line, what's wrong, and a fix.
5. **Rank findings:** must-fix (bug, crash, security, broken rule) → should-fix (maintainability) →
   nit (style). Don't block on nits.
6. **Confirm** the fix by re-reading or re-running, not by assuming.

### Checklist

- [ ] Does it do what was asked, for the user — both themes, both languages, small screens?
- [ ] MVVM respected: no IO or business rules in widgets, no `BuildContext` in ViewModels
      (see `architecture-mvvm`)?
- [ ] Errors handled and shown with localized text; empty and loading states covered?
- [ ] Controllers/subscriptions/timers disposed; `mounted` checked after `await`?
- [ ] New Equatable fields added to `props` and `copyWith`?
- [ ] No inline `Dio()`, no direct `launchUrl`, no hardcoded colours or text?
- [ ] Tests added after it works — and do they fail without the fix?
- [ ] Shorebird-patchable (code, and assets within the limits), or is a store release clearly flagged?
- [ ] README / docs / the matching skill updated if structure or behaviour changed?

### Issues most often caught

| Finding | Fix |
|---|---|
| HTTP call made inside a widget | Move to a data source → repository → use case → ViewModel |
| Link opened with `launchUrl` directly | the safe link helper |
| Colour hardcoded for one theme | Palette / `colorScheme` value that works in both |
| New state field not in `props` | Add to `props` and `copyWith`; UI otherwise won't rebuild |
| A guessed pixel gap above a floating bar | the bar's own height helper + a small gap |
| Animation without reduced-motion handling | Check `MediaQuery.disableAnimationsOf` |
| A new image/icon file for a simple visual | Material/Cupertino icon or `CustomPainter` (smallest patch) |


---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
