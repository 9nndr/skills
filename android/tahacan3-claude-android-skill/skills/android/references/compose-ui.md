# Compose UI

## Structure

- One screen = one `@Composable` entry + one ViewModel exposing a single `StateFlow<ScreenState>`. Collect with
  `collectAsStateWithLifecycle()`.
- Screens receive callbacks (`onSave`, `onBack`), not the NavController, so they preview and test in isolation.
- Every screen has one primary action, visually stronger than everything else. Hide options that do not apply right
  now; show advanced ones on demand. An empty state says what to do and has the button to do it
  ("No trackers yet" + "Add your first tracker").

## Text and languages

- Every user-visible string lives in `res/values/strings.xml`, with one folder per language (`values-tr/`). Update all
  of them in the same change.
- Counts use `<plurals>`, not `"%d times"`; lint's `PluralsCandidate` flags misses.
- Rules return language-independent values (an enum or sealed class plus numbers), and the UI or notification turns
  them into text in the current language. Rules and tests then never depend on the language, and a new language is
  only a new strings file. Word order and suffixes differ between languages, so build whole sentences per language
  instead of concatenating fragments.
- Format numbers, dates and times with the current locale; follow the device's 12/24-hour setting
  (`DateFormat.is24HourFormat(context)`).
- **Upper-casing is locale-sensitive.** In Turkish, `i`.uppercase() is `İ`. `uppercase()` without a locale uses the
  root locale and prints "NADIR" for "nadir"; pass the app's current locale.
- Per-app language: `androidResources { generateLocaleConfig = true }` and the system's per-app language setting work
  on Android 13+. Supporting older versions needs AppCompat's locale APIs; decide explicitly.

## Text fields

When code sets a field's text (e.g. editing an existing note), use `TextFieldValue(text, selection =
TextRange(text.length))`. With a plain `String` the cursor stays at the start and the user types in front of the old
text.

## Navigation and transitions

- If pages have no background of their own (a shared gradient behind everything), the default cross-fade shows both
  pages on top of each other. Give transitions explicit timing: fade the leaving page out first, then fade the new one
  in (about 0.3 s total).
- Set the predictive-back (`popEnter`/`popExit` and their predictive variants) transitions too. With 3-button
  navigation and predictive back, the library's default scaled the leaving page down without fading it, and it hung
  over the list before vanishing.
- Test back from the app's own arrow **and** from the system back gesture/button.

## Themes

- Support light and dark from the start. Every hard-coded `Color.White` "because the background is dark here" breaks in
  the other theme; search for literal colors before shipping dark mode.
- Status bar icon colors must follow the theme.
- Targeting Android 15 (API 35) or later makes edge-to-edge the default; pad content with window insets.

## Large screens: tablets, foldables, landscape

Android 16 ignores orientation and resizability restrictions on large screens for apps that target it, so a
phone-only portrait layout will be stretched across a tablet anyway. Design for width, not for device type.

- Decide layout from the **window size class**, never from the device or the orientation: a phone in landscape, a
  tablet in split screen and an unfolded foldable can all have the same width.

  ```kotlin
  val widthClass = currentWindowAdaptiveInfo().windowSizeClass   // androidx.compose.material3.adaptive
  val expanded = widthClass.isWidthAtLeastBreakpoint(WindowSizeClass.WIDTH_DP_EXPANDED_LOWER_BOUND)  // 840 dp
  ```

  Compact (< 600 dp): one pane, bottom navigation. Medium (600-840 dp): navigation rail. Expanded (>= 840 dp): list
  and detail side by side.
- `NavigationSuiteScaffold` switches between bottom bar, rail and drawer by window size;
  `ListDetailPaneScaffold` shows one or two panes and handles back between them.
- Cap reading width: a text column or a form wider than about 600-700 dp is hard to read. Center it with
  `Modifier.widthIn(max = 640.dp)` instead of stretching.
- A phone in landscape has width to spare and almost no height, so a bottom bar and stacked cards leave a sliver of
  content. When `maxWidth > maxHeight` (`BoxWithConstraints`), stand the navigation bar up on the left edge (the same
  pill, vertical, with the selected pill sliding along the other axis) and split a screen into two columns: the
  picture or summary on one side, the cards on the other. Give the screens the side bar's width through a
  `CompositionLocal` (like the bottom space) so content stays clear of it while the scenery runs under it.
- Put system-bar insets (`navigationBarsPadding()`) **inside** a scrolling column, after `verticalScroll`, not on the
  container around it. On the container they clip the content in a hard line above the gesture bar; inside the
  column the content scrolls under the bar and ends with the padding.
- A dialog taller than a landscape screen cuts off its buttons: wrap its content in `verticalScroll`.
- Layout that changes height when state changes (a session starts, a result appears) makes centered content jump.
  `Modifier.animateContentSize()` on the parts that change height moves it smoothly.
- Do not lock orientation (`screenOrientation`) in the manifest: it is ignored on large screens for new target SDKs
  and breaks foldables. Handle configuration changes by keeping state in ViewModels and `rememberSaveable`.
- "Did the user leave the app?" (a focus timer, a quiz, a lock screen): `ON_STOP` fires for both switching to another
  app and locking the phone. Tell them apart in `ON_STOP` with `PowerManager.isInteractive`: false means the screen
  went off, true means the user went elsewhere. Check on the emulator: `adb shell input keyevent KEYCODE_SLEEP`
  keeps the session, `KEYCODE_HOME` plus waiting does not. Keep the screen on while the session runs with
  `view.keepScreenOn = true` in a `SideEffect`.
- Foldables: avoid putting a button or text across the hinge in a half-opened (tabletop) posture; `WindowInfoTracker`
  reports the fold's position.
- Keyboard and mouse users on tablets and Chromebooks: every action reachable by Tab and Enter, visible focus, and
  hover states for clickable items.
- Test on the emulator's resizable or tablet and foldable profiles, and in split screen: rotate, fold and unfold,
  and check that no state is lost. Add a tablet width to the screenshot check below.

## Accessibility and legibility

- Contrast at least 4.5:1 for body text, measured against the real background (including gradients and glows), in both
  themes. Example fixes that passed: secondary gray `#64748B` (4.76:1 on white) to `#56657B` (5.93:1); green text
  `#10B981` (2.54:1) to `#047857` (5.48:1).
- Touch targets at least 48 dp. Give custom tabs, toggles and cards proper `semantics { role = ... }`.
- Numbers that change in place (timers, counters, prices) use tabular figures so the text does not wobble:
  `TextStyle(fontFeatureSettings = "tnum")`, if the font has the feature.
- Bundle fonts in the app; loading fonts from a remote server sends the user's IP to a third party (a privacy issue
  in some jurisdictions).

## Motion that feels physical

- Press feedback: scale cards to about 0.98 and small buttons to 0.92-0.96 while pressed, spring back on release
  (damping around 0.45, stiffness around 500), light haptic. Keep the pressed state at least ~90 ms so very short
  taps still show it.
- Strong ease-out for UI motion: `CubicBezierEasing(0.22f, 1f, 0.36f, 1f)`, 110 ms for presses, up to ~400 ms for
  entrances. `FastOutSlowInEasing` starts slowly and feels laggy for presses.
- Lottie: check the loop seam frame by frame (a layer ending one frame early shows an empty frame each loop). For a
  "disabled" state, desaturate with a color matrix instead of shipping a second animation.

## Lists

- `LazyColumn` items need stable `key`s.
- Drag-to-reorder: keep rows in a stable order in the composition tree and move them visually; swapping tree positions
  mid-gesture cancels the next quick drag. Save the order on cancel too.
- Horizontal scrolling lists can fade their edges (`drawWithContent` + `BlendMode.DstIn` gradient) so users see there
  is more.

## Check on screen, not only in code

For every UI change: light and dark, each language, 360 dp and 320 dp widths (and a tablet width if large screens
are supported), the largest font scale you support,
and an empty, a typical and a very full data set. Take screenshots and look at them (`device-testing.md`).
