# Determinism — making the set reproducible

The goal: running the capture again next release, on a different machine, in a different locale,
produces byte-comparable output apart from the intended content changes. Confidence marks as
defined in SKILL.md.

---

## 1. Seed demo data — never screenshot a live backend

Every harness gives you a launch-argument channel. Use it to switch the app onto a fixture store and
a stubbed network layer.

| Harness | Channel | Confidence |
| :--- | :--- | :--- |
| iOS `snapshot` | `setupSnapshot` injects `-FASTLANE_SNAPSHOT YES` and `-ui_testing`; add your own via `launch_arguments` in the Snapfile | `[verified: SnapshotHelper.swift, options.rb]` |
| Android `screengrab` | `launch_arguments`, forwarded as `-e key value` to `am instrument` | `[verified: screengrab options.rb + runner.rb]` |
| Maestro | `launchApp: { clearState: true, arguments: { seedDemoData: true } }` | `[verified: YamlFluentCommand.kt]` |

```swift
// iOS — in application(_:didFinishLaunchingWithOptions:)
if ProcessInfo.processInfo.arguments.contains("-FASTLANE_SNAPSHOT") {
    Environment.useFixtureStore()
    Environment.stubNetwork()
}
```

The arg name is `[verified]`; the `ProcessInfo` read is conventional `[unverified]`.

Rule: **the same flag that seeds data must also stub the network.** Otherwise a slow API turns one
locale's screenshot into a spinner and you will not notice until review.

---

## 2. Locale switching

**iOS.** `languages(['en-US','de-DE'])` in the Snapfile, plus `localize_simulator(true)`
`[verified: snapshot options.rb for both keys]`. Without `localize_simulator`, only the app bundle's
language switches — system-rendered UI (date pickers, share sheets, permission dialogs) stays in
English and the localized set is subtly wrong.

**Android.** `locales(['en-US','fr-FR'])` in the Screengrabfile **plus** the `@ClassRule
LocaleTestRule` in the test class. screengrab passes `-e testLocale <locale>` to the instrumentation
`[verified: runner.rb]`, and the rule is what applies it. The locale list has no effect without the
rule `[snippet]`.

Apple requires the same screenshot **size** across all localizations `[verified]` — localize the
content, not the device.

---

## 3. Animations off

- **Android, raw adb:** the three `*_animation_scale` globals set to `0` — see
  `android-devices.md` (`[unverified]` keys, check `adb shell settings list global`).
- **Android, screengrab:** already handled — `--no-window-animation` on every run
  `[verified: runner.rb]`.
- **iOS:** `setupSnapshot(app, waitForAnimations: true)` is the default, and
  `snapshot(_:timeWaitingForIdle:)` waits up to 20 s for the app to go idle
  `[verified: SnapshotHelper.swift]`. Also set `disable_slide_to_type(true)` `[verified: options.rb]`.
- **Maestro:** `- waitForAnimationToEnd` before every capture `[verified: YamlFluentCommand.kt]`.

---

## 4. Notifications and incidental UI

**iOS**

- `simctl status_bar override` pins clock, battery, and signal — see `ios-devices.md`.
- `erase_simulator(true)` guarantees no leftover banners or prior state `[verified: options.rb]`.
- Grant permissions up front so no alert appears mid-capture:
  `xcrun simctl privacy <udid> grant <service> <bundle-id>` `[verified]`.

**Android**

- Demo mode `notifications -e visible false` `[verified: AOSP demo_mode.md]`.
- Enable Do Not Disturb.
- Grant runtime permissions with `adb shell pm grant <pkg> <permission>` or `GrantPermissionRule`
  `[snippet]`.

**Maestro**

- `launchApp: { permissions: { all: allow } }` or the `setPermissions` command
  `[verified: YamlFluentCommand.kt]`.

---

## 5. Fixed clock

- **iOS:** `--time "9:41"` on the status-bar override. 9:41 is the conventional Apple marketing time
  `[unverified as a rule — it is convention, not a requirement]`.
- **Android:** demo mode `clock -e hhmm 0941`.

Both mechanisms are `[verified]`. Pin the clock even for internal builds — an unpinned clock is the
single most common reason a "identical" recapture diffs.

---

## 6. Freeze the device set

Hardcode simulator names and AVD ids in config, and **fail loudly** when
`xcrun simctl list devices` or `avdmanager list device` does not contain them. Xcode and SDK
upgrades silently rename and remove devices `[unverified as a general claim]`, and for AVDs
specifically, "device profile names can differ between SDK versions" `[snippet]`.

```bash
# Guard, run before the capture job
xcrun simctl list devices available | grep -q "iPhone 17 Pro Max" \
  || { echo "FAIL: iPhone 17 Pro Max not installed"; exit 1; }

avdmanager list device -c | grep -qx "pixel_7" \
  || { echo "FAIL: pixel_7 profile missing from this SDK"; exit 1; }
```

A silent substitution to a different device is worse than a failed job — it produces a screenshot
set at the wrong pixel size that looks fine until the store rejects it.

---

## 7. Record what produced the set

Write a small manifest next to the screenshots: tool versions (`xcrun simctl --version`,
`adb --version`, `fastlane --version`), the device names and ids used, the measured pixel size of
each file, the locale list, and the commit SHA of the app build. Next release, the diff in that
manifest explains any diff in the images.
