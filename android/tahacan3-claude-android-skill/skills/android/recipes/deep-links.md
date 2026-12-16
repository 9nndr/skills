# Deep links (open a screen from a link)

A link such as `myapp://item?id=5` opens that item's screen, from another app, a notification, a widget or an `adb`
command. This recipe adds a custom-scheme link; web links (`https://...`) need extra steps, listed at the end.

## 1. Declare what the app opens

```xml
<!-- AndroidManifest.xml, inside the MainActivity element, next to the launcher filter -->
<intent-filter>
    <action android:name="android.intent.action.VIEW" />
    <category android:name="android.intent.category.DEFAULT" />
    <category android:name="android.intent.category.BROWSABLE" />
    <data android:scheme="myapp" android:host="item" />
</intent-filter>
```

## 2. Attach the link to the route

With type-safe navigation the route's properties become the link's arguments:

```kotlin
composable<EditRoute>(deepLinks = listOf(navDeepLink<EditRoute>(basePath = "myapp://item"))) {
    ItemEditScreen(onDone = { navController.popBackStack(ItemsRoute, inclusive = false) })
}
```

`import androidx.navigation.navDeepLink`. A property without a default value becomes a path segment
(`myapp://item/5`); one with a default (the starter's `EditRoute(id = NEW)`) becomes an optional query parameter
(`myapp://item?id=5`). Navigation Compose handles the incoming intent itself, also when the app is already open
(`onNewIntent`); no code in `MainActivity` is needed.

## What was checked on the emulator

| Command | Result |
| --- | --- |
| `adb shell am start -a android.intent.action.VIEW -d "myapp://item?id=1"` (app not running) | Edit screen of item 1; Back goes to the list, because the library adds the start destination under it |
| same, with an id that does not exist (`id=999`) | The screen closes and the list shows (the starter's "deleted elsewhere" path) |
| `myapp://item?id=abc` | Opens a **new item** screen: a value that is not a number falls back to the default |
| `myapp://item` on a fresh install, with the welcome flow of `onboarding.md` | The welcome flow shows first; after "Skip" the linked screen opens. The link is not lost |

## Pitfalls

- **Treat every link as untrusted input.** Any app or web page can fire it. A link may open a screen, never delete
  data or send anything by itself; the screen asks the user, as it would after a tap.
- **Bad values.** If a wrong argument must not open anything, give the route property no default (a path segment), or
  check it in the ViewModel and leave the screen (like the deleted-item path above).
- **The activity must be exported** (it is, as the launcher activity). An exported activity with a filter is
  reachable by every app, which is the point; do not put anything private behind a link.
- **Launch mode.** `standard` creates a new activity per link when the task already exists; fine for most apps. If a
  link should reuse the open window, use `android:launchMode="singleTop"` and test that Back still behaves.
- **Notifications and widgets** should open screens with a `PendingIntent` carrying the same `VIEW` intent and
  `FLAG_IMMUTABLE`, so there is one way into each screen (`references/notifications-and-alarms.md`, `references/widgets.md`).
- **Test navigation, not just the parser:** the `adb` commands above are the cheapest end-to-end test. The scheme
  and host belong in one place; do not hard-code them in several screens.

## Web links (`https://example.com/item/5`)

These open the app straight from a browser or another app without a chooser, but only once Android has verified that
the site's owner approves the app:

1. Add `android:autoVerify="true"` to a `VIEW` filter with `android:scheme="https"` and your `android:host`.
2. Serve `https://<host>/.well-known/assetlinks.json` with the app's package name and the SHA-256 fingerprint of the
   signing key. For Play builds use the **Play app signing** certificate from Play Console, not the upload key.
3. Check with `adb shell pm get-app-links <package>`; state `verified` means it works.

This part was **not** tried here (it needs a real domain). Without verification the link still works, but Android shows
a chooser or opens the browser, so do not rely on it for flows like sign-in.
