---
name: state-management-bloc
description: Writing ViewModels as flutter_bloc Cubits with equatable states — naming, sealed vs copyWith states, one-off UI actions, emitting safely after await, providing screen-level and app-wide Cubits, and testing with bloc_test. Use when creating or changing a Cubit/ViewModel or its state, wiring BlocProvider/BlocBuilder/BlocListener, or a UI that doesn't rebuild.
---

# State management (flutter_bloc + equatable)

## Look first

Find an existing ViewModel and its state file and follow the same naming and style. Check the
app root for Cubits that are already app-wide before creating a new one.

## State shapes

- **Screens that load:** a `sealed` family — `XLoading`, `XLoaded(data)`, `XError(message?)` —
  rendered with an exhaustive `switch`.
- **Long-lived state with many fields:** one Equatable class with `copyWith`.
- **A page with independently loaded sections** (header + list, detail + related): one Cubit (or
  one state slot) per section, each with its own loading / loaded / unavailable cases, so one
  failure can't replace the whole page with an error state. See `ui-layout-widgets` → "One failing
  part never breaks the page".
- **Paginated lists:** the loaded state carries `page`, `hasMore`, `isLoadingMore` and
  `loadMoreFailed`; see the `pagination` skill.
- **Adding a field:** update the constructor default, `copyWith` **and** `props` together. A field
  missing from `props` makes new states look equal, so nothing rebuilds.

## Rules

- No `BuildContext`, navigation, dialogs, or service-locator calls inside a Cubit.
- One-off actions (show an ad, open a page) **return a value** to the View instead of putting
  "navigate now" into state.
- After every `await`: `if (isClosed) return;` before `emit`. Skip emits that change nothing.
- Cancel timers and stream subscriptions in `close()`.
- A Cubit shared by several screens is a singleton provided with `BlocProvider.value`; put
  "only run if needed" logic inside the Cubit, not in the View.
- Something drawn above every route can't be covered by an overlay inside a route — model
  "covered/hidden" as state and set it from the widget that opens the cover.

## Providing and reading

- Per screen: `BlocProvider(create: (_) => locator<XViewModel>()..load())` in the page.
- App-wide: once at the app root; mirror the same list in the widget-test helper.
- `context.read` to call methods (fine in `initState`), `BlocBuilder`/`context.watch` to rebuild,
  `BlocListener` for side effects.

## Testing

`blocTest` for emitted sequences, plain `test` for returned values, mocks for use cases. Assert
what the user would see, not internal fields.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
