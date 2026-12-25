---
name: links-sharing-device-info
description: Opening links safely with url_launcher through one helper, sharing with share_plus, reading version info with package_info_plus, a stable device id with device_info_plus + uuid, and calling native code through a MethodChannel (e.g. changing the app icon). Use when opening a URL, adding a share button, showing the app version, identifying the device, or adding a platform channel.
---

# Links, sharing and device info

## Opening links (url_launcher)

- One link helper class used everywhere:
  - `open(url)` — browser or the handling app, falling back to an in-app browser tab;
  - `openInAppBrowser(url)` — for your own domains (avoids a deep-link loop back into the app);
  - adds `https://` to bare domains and **never throws** on a bad URL.
- Never `canLaunchUrl` before launching — on Android 11+ it returns false unless the manifest
  declares `<queries>`. Just try `launchUrl` and fall back.
- Never call `launchUrl` directly from a widget.

## Sharing (share_plus)

`SharePlus.instance.share(ShareParams(text: '$title\n\n$url'))` from the page, using entity
fields; fall back to a summary when there's no URL.

## App and device info

- `package_info_plus`: version and build number, injected once (`@preResolve`); used for headers,
  update checks and an "About/version" row.
- `device_info_plus` + `uuid`: a device id from the hardware id when available, otherwise a random
  UUID v4, saved in preferences so it stays stable. Send it only to your own backend.

## Platform channels

- One channel name per capability, same on Android and iOS; Dart wraps it in a small service class.
- Return typed errors (`UNSUPPORTED`, `FAILED`) and handle them in Dart.
- Keep method names and arguments identical in Dart, Kotlin and Swift — change all three together.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
