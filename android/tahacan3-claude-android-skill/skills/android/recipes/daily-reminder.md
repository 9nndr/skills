# Daily reminder

A notification every day at a time the user picks. It survives reboots, app updates, clock and time-zone changes.
It uses an inexact alarm, which needs no special permission and is allowed on Google Play for any app; it can be
late by up to about an hour under Doze. For "exactly at 08:00" read the exact-alarm section of
`references/notifications-and-alarms.md` first: it needs a permission that is off by default on Android 14+.

## 1. The rule: when is the next one?

```kotlin
// domain/Reminders.kt
object Reminders {
    /** The next [time] after [now], in the zone of [now]. Handles DST: a missing 02:30 moves to the next valid time. */
    fun next(now: ZonedDateTime, time: LocalTime): ZonedDateTime {
        val today = now.toLocalDate().atTime(time).atZone(now.zone)
        return if (today.isAfter(now)) today else now.toLocalDate().plusDays(1).atTime(time).atZone(now.zone)
    }
}
```

```kotlin
class RemindersTest {
    private val zone = ZoneId.of("Europe/Berlin")
    @Test fun `later today, else tomorrow`() {
        val now = ZonedDateTime.of(2026, 3, 10, 7, 0, 0, 0, zone)
        assertEquals(8, Reminders.next(now, LocalTime.of(8, 0)).hour)
        assertEquals(11, Reminders.next(now.withHour(9), LocalTime.of(8, 0)).dayOfMonth)
    }
    @Test fun `spring forward gap`() {   // 2026-03-29 02:30 does not exist in Berlin
        val now = ZonedDateTime.of(2026, 3, 28, 23, 0, 0, 0, zone)
        assertEquals(LocalTime.of(3, 30), Reminders.next(now, LocalTime.of(2, 30)).toLocalTime())
    }
}
```

## 2. Settings

Store the time in DataStore as minutes of the day (`intPreferencesKey("reminder_minutes")`), `null` when off. Expose
`val reminder: Flow<LocalTime?>`.

## 3. Scheduler, receiver, channel

```kotlin
// platform/ReminderScheduler.kt
object ReminderScheduler {
    private const val CHANNEL = "reminders"

    fun createChannel(context: Context) {
        val channel = NotificationChannel(CHANNEL, context.getString(R.string.reminder_channel), NotificationManager.IMPORTANCE_DEFAULT)
        context.getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
    }

    private fun pending(context: Context) = PendingIntent.getBroadcast(
        context, 0, Intent(context, ReminderReceiver::class.java).setAction(ReminderReceiver.FIRE),
        PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
    )

    /** Cancels, then schedules the next one if [time] is set. Call after every change and from the receiver. */
    fun schedule(context: Context, time: LocalTime?) {
        val alarms = context.getSystemService(AlarmManager::class.java)
        alarms.cancel(pending(context))
        if (time == null) return
        val at = Reminders.next(ZonedDateTime.now(), time).toInstant().toEpochMilli()
        alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending(context))
    }

    fun show(context: Context) {
        if (Build.VERSION.SDK_INT >= 33 &&
            context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
        val open = PendingIntent.getActivity(
            context, 0, Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
            PendingIntent.FLAG_IMMUTABLE,
        )
        val notification = NotificationCompat.Builder(context, CHANNEL)
            .setSmallIcon(R.drawable.ic_launcher_foreground)
            .setContentTitle(context.getString(R.string.reminder_title))
            .setContentText(context.getString(R.string.reminder_text))
            .setContentIntent(open)
            .setAutoCancel(true)
            .build()
        NotificationManagerCompat.from(context).notify(1, notification)
    }
}

class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        // Exported for system broadcasts, so anyone can call it: act only on the actions we expect.
        if (intent.action !in ACTIONS) return
        val pending = goAsync()
        CoroutineScope(SupervisorJob() + Dispatchers.IO).launch {
            try {
                val time = context.container.settings.reminder.first()
                if (intent.action == FIRE && time != null) ReminderScheduler.show(context)
                ReminderScheduler.schedule(context, time)       // always plan the next one
            } finally { pending.finish() }
        }
    }

    companion object {
        const val FIRE = "com.example.starter.REMINDER"
        private val ACTIONS = setOf(
            FIRE, Intent.ACTION_BOOT_COMPLETED, Intent.ACTION_MY_PACKAGE_REPLACED,
            Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED,
        )
    }
}
```

The small icon must be a white-on-transparent vector; the launcher foreground of the starter is one.

Call `ReminderScheduler.createChannel(this)` in `Application.onCreate`, and `schedule(...)` whenever the setting
changes.

Manifest:

```xml
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />

<receiver android:name=".platform.ReminderReceiver" android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.BOOT_COMPLETED" />
        <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
        <action android:name="android.intent.action.TIME_SET" />
        <action android:name="android.intent.action.TIMEZONE_CHANGED" />
    </intent-filter>
</receiver>
```

The alarm's own intent names the class explicitly, so `FIRE` needs no intent filter.

## 4. Settings UI and the permission

A switch "Daily reminder" and the time (`TimePicker` in a dialog, following the device's 12/24-hour setting). When
the user turns it on, ask for the notification permission on Android 13+ right then, where the reason is obvious:

```kotlin
val ask = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
    if (granted) viewModel.setReminder(time) else viewModel.showPermissionHint()
}
// on switch on:
if (Build.VERSION.SDK_INT >= 33) ask.launch(Manifest.permission.POST_NOTIFICATIONS) else viewModel.setReminder(time)
```

If it is denied, keep the switch on and show a card with a button to the app's notification settings
(`Settings.ACTION_APP_NOTIFICATION_SETTINGS`); do not ask again in a loop (`references/permissions.md`).

## Check on the emulator

```bash
adb -s emulator-5554 shell dumpsys alarm | grep -A3 com.example.starter     # is it scheduled, and when
adb -s emulator-5554 shell am broadcast -n com.example.starter/.platform.ReminderReceiver -a com.example.starter.REMINDER   # fire now (debuggable build)
```

The receiver posts only when a reminder time is saved, so turn the reminder on in the app before firing it; with
no time saved the broadcast completes and nothing shows. Then reboot the emulator (`adb -s emulator-5554 reboot`) and check `dumpsys alarm` again: the alarm must be back.
Grant the notification permission first (`adb -s emulator-5554 shell pm grant <package> android.permission.POST_NOTIFICATIONS`,
emulator only), or the first check fails for the wrong reason.
