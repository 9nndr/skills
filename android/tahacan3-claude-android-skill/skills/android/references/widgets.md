# Home screen widgets (Glance)

Jetpack Glance writes widgets in a Compose-like API, but it renders to `RemoteViews`: only Glance's own composables
work, there is no `Canvas`, no custom drawing and no Material components.

## Pieces

- A `GlanceAppWidget` subclass (content) and a `GlanceAppWidgetReceiver` subclass (declared in the manifest, exported,
  with `android.appwidget.action.APPWIDGET_UPDATE` and a `res/xml/*_info.xml` provider file).
- `provideGlance(context, id)` reads data, then `provideContent { ... }`. Inside, collect flows with
  `collectAsState(initial = null)` and render a neutral state while `null`.
- Widgets run in the app process; reach the Repository through the application container.

## Size-dependent layouts

Declare `SizeMode.Responsive(setOf(small, medium, large))` and branch on `LocalSize.current`. Example that worked:
1x1 shows only a progress ring, 2x2 one item with a big number and a "+" button, 4x2 the day's list. Re-test each
size: launcher grids differ between phones.

## Drawing

Rings, charts and gradients have to be bitmaps: draw on an Android `Canvas` into a `Bitmap` and show it with
`Image(ImageProvider(bitmap))`. Size it to the widget in pixels so it stays sharp, and keep it small: bitmaps travel
through IPC to the launcher.

## Actions

- `actionRunCallback<MyAction>(parameters)` runs code without opening the app (mark a habit done, add to a counter).
  Write through the Repository, then refresh.
- Open the app at a specific screen with `actionStartActivity` and an intent the app's navigation understands.
- Configurable widgets ("pick which item to show") declare a configuration activity with
  `android.appwidget.action.APPWIDGET_CONFIGURE`, exported, `taskAffinity=""` and `excludeFromRecents`.

## Keeping widgets fresh

- Refresh after every data change, from one place, debounced:

  ```kotlin
  scope.launch {
      combine(repository.items, repository.allEntries, billing.isPro, ::Triple)
          .distinctUntilChanged()
          .debounce(300)
          .collectLatest { MyWidget().updateAll(context) }
  }
  ```

  Writes from the app, a notification button or another widget then show everywhere at once.
- The date changes at midnight without any data change. `updatePeriodMillis` has a 30-minute minimum, so expect up to
  ~30 minutes of delay unless you schedule an alarm or work at midnight.
- Data from the network (e.g. a partner's progress) needs its own trigger: refresh when a push arrives, plus the
  periodic update as a fallback.
- Do not rebuild flows on every composition (`remember(key) { flow.map { ... } }`): lint flags it and it re-queries
  each time.

## Gating

If widgets are a paid feature, render a locked state with a button that opens the upgrade screen; do not leave a
blank widget. Re-render when the entitlement changes (include it in the refresh trigger above).
