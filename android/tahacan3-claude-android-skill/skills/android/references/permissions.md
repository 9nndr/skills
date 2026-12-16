# Runtime permissions

How to ask for dangerous permissions (camera, location, microphone, contacts, media) from Compose, and how to avoid
asking at all. Notification and exact-alarm permissions have their own rules in `notifications-and-alarms.md`.

## First, try not to need it

| Need | Without a permission |
| --- | --- |
| Pick a photo or video | Photo picker: `ActivityResultContracts.PickVisualMedia()`. No `READ_MEDIA_*` needed, works back to API 19 through Google Play services |
| Pick or save any file | Storage Access Framework: `OpenDocument()`, `CreateDocument("application/json")` |
| Take one photo | `ActivityResultContracts.TakePicture()` hands off to the camera app; no `CAMERA` permission unless you declare it in the manifest anyway |
| Pick a contact | `ActivityResultContracts.PickContact()` returns one contact without `READ_CONTACTS` |
| Rough location for weather, a country | `ACCESS_COARSE_LOCATION` only, or ask the user for a city |

Google Play rejects or restricts apps that declare broad permissions (`READ_MEDIA_IMAGES` for a profile photo,
`MANAGE_EXTERNAL_STORAGE`, background location) without a core feature that needs them. Every permission you declare
also appears in the store listing and the data safety form (`play-store-launch.md`).

## The flow

1. **Ask in context.** Request when the user taps the feature that needs it ("Scan barcode"), never at app start.
2. **Explain before the system dialog when it helps**: a short in-app screen or sheet saying what you will do with
   it. Show it always the first time for sensitive permissions, and when `shouldShowRequestPermissionRationale`
   returns `true` (the user has denied once).
3. **Handle all three outcomes**: granted; denied (the feature stays available to try again); denied permanently (the
   system no longer shows the dialog, so offer a button to the app's settings page).
4. **Check again when the screen comes back** (`ON_RESUME`): the user may have changed it in Settings, and the
   system can revoke permissions of unused apps (auto-reset).
5. **The app keeps working without it.** Disable or hide only the feature that needs it.

```kotlin
@Composable
fun rememberPermissionState(permission: String, onResult: (Boolean) -> Unit = {}): PermissionUi {
    val context = LocalContext.current
    val activity = context.findActivity()
    var granted by remember { mutableStateOf(context.hasPermission(permission)) }
    var askedOnce by rememberSaveable { mutableStateOf(false) }

    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        granted = ok; askedOnce = true; onResult(ok)
    }
    // Re-check after returning from Settings.
    LifecycleResumeEffect(permission) {
        granted = context.hasPermission(permission)
        onPauseOrDispose { }
    }
    return PermissionUi(
        granted = granted,
        showRationale = !granted && activity.shouldShowRequestPermissionRationale(permission),
        // Denied, asked before, and the system will not show the dialog again.
        permanentlyDenied = !granted && askedOnce && !activity.shouldShowRequestPermissionRationale(permission),
        request = { launcher.launch(permission) },
    )
}

data class PermissionUi(
    val granted: Boolean, val showRationale: Boolean, val permanentlyDenied: Boolean, val request: () -> Unit,
)

fun Context.hasPermission(p: String) =
    ContextCompat.checkSelfPermission(this, p) == PackageManager.PERMISSION_GRANTED

tailrec fun Context.findActivity(): Activity = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> error("no activity")
}

fun Context.openAppSettings() = startActivity(
    Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", packageName, null))
        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
)
```

- `shouldShowRequestPermissionRationale` is `false` both before the first request and after a permanent denial. Only
  the `askedOnce` flag tells them apart, and it resets when the process dies. If that matters, store "asked" per
  permission in DataStore (`architecture-and-data.md`).
- From Android 11, denying the same permission twice makes the denial permanent for that install.
- Accompanist's permissions library does the same and is still marked experimental; a small helper like the one above
  avoids the dependency.
- Several permissions at once (`RequestMultiplePermissions`) only when the feature needs all of them together, such
  as camera and microphone for video.

## Location

- Request `ACCESS_COARSE_LOCATION` and `ACCESS_FINE_LOCATION` **together** in one request: from Android 12 the user
  may grant only approximate, and the app must work with it.
- Background location (`ACCESS_BACKGROUND_LOCATION`) is a separate, later request after foreground access is granted,
  sends the user to Settings on Android 11+, and needs a Play Console declaration with a video. Avoid it unless
  location in the background is the app's core feature; a foreground service with type `location` started from a
  visible action is usually enough.
- Use the fused location provider's `getCurrentLocation` for a one-off fix instead of keeping updates running.

## Foreground services

From Android 14 every foreground service declares a type (`camera`, `location`, `mediaPlayback`, `dataSync`, ...)
and the matching `FOREGROUND_SERVICE_<TYPE>` permission, and must hold the runtime permission that type needs
before starting. Play asks for a declaration for each type. Prefer WorkManager for work that does not need to run
while the user watches.

## Testing

- Grant or revoke on an emulator: `adb -s <serial> shell pm grant <package> android.permission.CAMERA` and
  `pm revoke`. Emulator only; on the user's phone change permissions only through the system UI, and only if they ask.
- `pm reset-permissions` is device-wide; do not use it, and never on a phone.
- Walk all three outcomes: grant, deny once (rationale appears), deny twice (settings button appears), then grant in
  Settings and return (the feature turns on without restarting).
- Revoking a permission in Settings kills the app's process. Check that the screen restores its state afterwards.
