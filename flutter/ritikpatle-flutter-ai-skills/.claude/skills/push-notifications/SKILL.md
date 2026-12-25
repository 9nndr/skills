---
name: push-notifications
description: Push notifications with firebase_messaging and flutter_local_notifications — permission, showing messages while the app is open, handling taps from background and from a closed app, a top-level background handler, routing taps through the deep-link handler, lenient payload parsing, and per-platform setup. Use when changing notification handling, payloads, channels, or what a notification tap opens.
---

# Push notifications (firebase_messaging, flutter_local_notifications)

## Look first

Find the notification service (usually `lib/core/notifications/`) and the payload model.

## Flow

1. **Start-up:** ask permission (`alert`, `badge`, `sound`), create the Android channel, set up
   local notifications.
2. **App open** (`onMessage`): the system doesn't show it — display it yourself with
   `flutter_local_notifications`.
3. **Tap while in background** (`onMessageOpenedApp`) and **tap that launched the app**
   (`getInitialMessage()`): parse the payload and route it.
4. **Background data messages:** a **top-level** function registered with
   `onBackgroundMessage` (not a method, not a closure).

## Routing and safety

- Turn the payload into a link/action and send it through the app's deep-link handler — the same
  path as web links.
- Parse payloads leniently (nullable fields, defaults); treat them as untrusted — only known
  screens, no arbitrary URLs opened directly.

## Platform setup

- Android: notification channel, small icon, `POST_NOTIFICATIONS` permission on Android 13+.
- iOS: Push Notifications capability, `remote-notification` background mode, and the APNs key
  uploaded to **each** flavor's Firebase project.
- Test against the right flavor — each has its own Firebase project and token.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
