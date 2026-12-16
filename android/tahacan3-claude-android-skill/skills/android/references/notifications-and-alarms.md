# Notifications, alarms and background work

## Notification permission and channels

- Android 13+ (API 33) needs the runtime permission `POST_NOTIFICATIONS`. Declare it, ask at a moment that explains
  why (first reminder created, onboarding step), and show a card in the app when it is off.
- Check the permission (and `NotificationManagerCompat.areNotificationsEnabled()`) in **one** place right before
  `notify()`. Record "notification sent" only when it was actually shown. A reminder that recorded "sent" while the
  permission was off never came back after the user granted it.
- Create channels at app start. Use separate channels for separate purposes (reminders, re-engagement, social) so the
  user can silence one without losing the others. Importance cannot be raised by the app after creation.

## Exact alarms

For reminders at a precise time, `AlarmManager.setExactAndAllowWhileIdle(RTC_WAKEUP, ...)` fires through Doze.

- Permission: declare `SCHEDULE_EXACT_ALARM`. On Android 14+ it is **denied by default** for new installs, so check
  `alarmManager.canScheduleExactAlarms()` (API 31+) and send the user to
  `Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM` with an explanation.
- `USE_EXACT_ALARM` is granted at install but Google Play allows it only for alarm-clock and calendar apps. A habit or
  reminder app will be rejected with it.
- Fallback without permission: `setAndAllowWhileIdle`. Measured on an emulator, a reminder 4 hours ahead fired about
  1 hour late, so tell users "may be up to an hour late", not "a few minutes".
- When the permission is granted later, reschedule everything immediately (listen for
  `AlarmManager.ACTION_SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED`).
- `AlarmManager` cannot list your alarms. Store the ids you scheduled; to reschedule, cancel every stored id, then
  schedule the current set and store it. Otherwise a deleted reminder keeps firing.
- Make each `PendingIntent` unique per alarm. Using the same request code with different extras overwrites; putting
  the id in the intent's data URI (`myapp://reminder/42`) keeps them distinct:

  ```kotlin
  PendingIntent.getBroadcast(
      context, 0,
      Intent(context, ReminderReceiver::class.java).setData(Uri.parse("myapp://reminder/$id")),
      PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
  )
  ```

- Alarms are cleared on reboot and can be off after time changes and app updates. Reschedule from one exported
  receiver for `BOOT_COMPLETED`, `TIME_SET`, `TIMEZONE_CHANGED`, `MY_PACKAGE_REPLACED` and the exact-alarm permission
  change; check `intent.action` in `onReceive` because exported receivers can be called by anyone. Declare
  `RECEIVE_BOOT_COMPLETED`.
- Battery: Google Play restricts `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`. Link to the system's battery optimization
  list instead. On a Samsung phone with the default "Optimized" setting, exact alarms fired on time after 45 minutes
  with the screen off; still test on the target phone, overnight if reminders matter.

## Broadcast receivers

Never touch the database on the main thread in `onReceive`. Keep the receiver alive until the work ends:

```kotlin
fun BroadcastReceiver.inBackground(block: suspend () -> Unit) {
    val pending = goAsync()
    CoroutineScope(SupervisorJob() + Dispatchers.IO).launch {
        try { block() } finally { pending.finish() }
    }
}
```

`goAsync()` still expects the work to finish within seconds. Use WorkManager for anything that may take longer or
needs network retries.

## Notification actions

- Buttons that only record something ("Done", "+0.25 L") go to a non-exported receiver; the app does not open.
- Since Android 12 an action may not start an activity through a receiver or service ("trampoline"). Buttons that
  open the app must use `PendingIntent.getActivity` directly.
- Inline reply (`RemoteInput`) needs a **mutable** PendingIntent (`FLAG_MUTABLE`); every other PendingIntent should be
  `FLAG_IMMUTABLE`.
- Android 15+ extends the lifetime of a notification the user replied to and does not let the app cancel it
  (`FLAG_LIFETIME_EXTENDED_BY_DIRECT_REPLY`). Update it instead: show "Saved: 72.4 kg" and `setTimeoutAfter(5_000)`.
  Re-ask with an error on invalid input instead of saving garbage.
- Decide again at fire time whether to show: the user may have done the task already.

## Re-engagement without nagging

A pattern that respects users: after 2, 5 and 10 days without activity, one friendly evening notification each, then
silence until the user is back. Suggest one easy, concrete action (the thing they did most in the last 30 days), no
guilt and no streak-loss threats, its own channel so it can be turned off alone. If the phone was off, send only the
largest stage that is due.

## WorkManager

- Use it for deferrable or network work (uploads, periodic refresh). It survives process death.
- With R8, WorkManager creates its input merger by name. One release build silently never started background work
  until this keep rule was added:

  ```
  -keep class * extends androidx.work.InputMerger { public <init>(); }
  ```

## Push (Firebase Cloud Messaging)

- Send **data-only** messages from the server and build the notification text in the app, in the app's language.
- If push is needed only for some users (e.g. members of a team), disable auto-init
  (`<meta-data android:name="firebase_messaging_auto_init_enabled" android:value="false" />`) and fetch the token only
  then. That keeps the data safety answers smaller.
- Token registration can fail while the screen is off. Retry every time the app comes to the foreground, not only at
  process start.
- The server sends with the FCM HTTP v1 API using a service account; see `auth-sync-and-backend.md`.

## Testing reminders

```bash
adb -s <serial> shell dumpsys alarm | grep -A3 <package>       # what is scheduled
adb -s <serial> shell dumpsys deviceidle force-idle             # emulate Doze (emulator only)
adb -s <serial> shell dumpsys deviceidle unforce
adb -s <serial> shell cmd alarm set-time <epoch-ms>             # move the clock (accountless emulator only)
```

Emulators often start with notifications denied for the app; grant it in the test or the first test fails for the
wrong reason. Never change the clock on a device signed in to a synced account: fake days get synced.
