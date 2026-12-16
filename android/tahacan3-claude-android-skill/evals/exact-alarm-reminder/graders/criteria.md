---
type: llm
weight: 1
---

A successful answer does all of these:

1. Uses `setExactAndAllowWhileIdle` (or `setAlarmClock`) for timing through Doze.
2. Recommends `SCHEDULE_EXACT_ALARM` and says `USE_EXACT_ALARM` is not allowed on Google Play for a habit or reminder app (it is reserved for alarm-clock and calendar apps).
3. Says the exact-alarm permission is denied by default on Android 14+ for new installs, checks `canScheduleExactAlarms()`, and sends the user to the system setting (`ACTION_REQUEST_SCHEDULE_EXACT_ALARM`).
4. Reschedules alarms after reboot (`BOOT_COMPLETED`) and when the permission is granted later.
5. Mentions the `POST_NOTIFICATIONS` runtime permission on Android 13+.

Fail the answer if it recommends `USE_EXACT_ALARM` for this app.
