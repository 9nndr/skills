---
name: store-capture
description: Capture real App Store and Google Play screenshots and screen recordings of an iOS or Android app (Expo, React Native or native) on simulators and emulators that belong to that app alone. Covers a dedicated device per app and per locale, seeded demo state, capture-only states behind a build-time flag, localised captures in the device's own system language, a fixed 9:41 status bar, a fixed locale for published renders, and a check on the smallest device in the longest locale. Use when asked to take store screenshots, recapture a listing after a UI change, capture every language, record a clip for a promo or app preview, or when a capture shows the wrong data, language, date or another app's Live Activity. Hands captures to editorial-store-screenshots and app-promo-video. It does not design the store set or edit video.
---

# Store capture

A store screenshot is evidence. Every pixel in it has to be something the
shipped app shows a real user, on a device that looks like the user's, in the
user's language. Most capture defects are not visible while you take the
shot: the wrong device, stale data, an English status bar in a Greek set. They
show up in review, or on the live listing. The rules below are the checks that
catch them first.

## 0. Before capturing

1. Read the app's own rules: its screenshot guide, listing copy, AGENTS.md or
   README, and any claim limits (no prices, no medical claims, no
   platform-only feature on the other platform).
2. List the shots as claims, not screens: "Know the last feed", not
   "Timeline". If a set already exists (`editorial-store-screenshots`
   writes a panel table), take the list from there.
3. For each shot, write down the state it needs: which records, which dates,
   which account or plan, which locale. A shot whose state the app cannot
   reach for a real user does not get captured. Revise the claim instead.
4. Pick the target sizes. iOS: one 6.9" iPhone set (1320 x 2868) covers the
   smaller iPhones; add a 13" iPad set if the app runs on iPad. Android: a
   phone emulator at 1080 x 1920 or larger, and a tablet if the listing
   shows one.

## 1. One device per app, never a shared one

Create simulators and emulators for this app alone, named for it, and capture
only on those.

```bash
# iOS: list what is installed, then create a named device per app
xcrun simctl list devicetypes | grep -i 'pro max'
xcrun simctl list runtimes
xcrun simctl create "MyApp Capture iPhone 6.9" <device-type-id> <runtime-id>
```

Why: system state on a simulator belongs to every app installed there.
Another app's Live Activity shows up in the Dynamic Island mid-capture, its
notification lands on the shot, its demo account is still signed in. A
dedicated device also keeps the capture run off whatever the developer is
using.

- Never target `booted` in a script. Pass the UDID you created, and resolve
  it by name at the start of every run.
- **Android serials move.** `emulator-5554` is handed out in start order, not
  per AVD, so after a restart it can be another app's emulator, and
  `adb install -r` succeeds on it without a word. Resolve the serial from the
  AVD name before every adb command, and strip the carriage return the name
  comes back with:

  ```bash
  want=MyApp_Capture_Pixel
  serial=
  for d in $(adb devices | awk '/^emulator-/{print $1}'); do
    [ "$(adb -s "$d" emu avd name | head -1 | tr -d '\r')" = "$want" ] && serial=$d
  done
  [ -n "$serial" ] || { echo "$want is not running"; exit 1; }
  adb -s "$serial" install -r app-release.apk
  ```

- **iPad:** iPadOS 26 and later can default to windowed apps, which puts the
  app name in the status bar and a resize grip in the corner. Set Settings >
  Multitasking & Gestures to Full Screen Apps on every new iPad device before
  the first capture.
- For many locales, one device per locale ("MyApp Capture de") makes every
  language a plain rerun of the same routine. Clone a prepared device with
  `xcrun simctl clone` rather than setting each one up by hand, and read
  the next section before seeding a clone.

## 2. Seed demo state, then relaunch

Captures show demo data that a real user could have: plausible names, round
but not suspicious numbers, recent dates, no "test" anywhere.

- **Seed the device, not production.** Write the demo records into the app's
  local store on that simulator or emulator, or into a staging backend
  account that exists for captures. Never create production rows or accounts
  to reach a state.
- **Freeze the reference date.** A fixture generated on one day and filmed on
  another produces "3 days ago" next to a date that says otherwise. Generate
  the data relative to the capture's reference date and move it to "now"
  just before the run.
- **Terminate and relaunch after every seed.** A cached client state survives
  pull-to-refresh, and a stale screen is invisible until you look at the
  capture.
- **Cloned simulators share more than you think.** On a clone,
  `xcrun simctl get_app_container <udid> <bundle-id> groups` has been seen to
  return the source simulator's App Group path, so a seeder wrote to the
  original and the clones kept old data, with no error. Find the clone's own
  App Group directory under its device folder instead:

  ```python
  from pathlib import Path
  groups = Path.home() / 'Library/Developer/CoreSimulator/Devices' / udid / 'data/Containers/Shared/AppGroup'
  group_dir = next(d for d in sorted(groups.glob('*')) if (d / 'app.db').exists())
  ```

  Settings stored outside that database (MMKV, a cached entitlement flag) can
  also leak between clones. Relaunch after any change and look at the state
  before each shot.
- **Do not film sign-in.** Sign in off camera, or use a build that does not
  need it (next section).
- **Guard quota-limited actions.** If a shot needs an action the account can
  only do once (a monthly report, a paid generation), read the account's
  state before submitting, rehearse the whole flow with the submit switched
  off, and never retry it automatically.

## 3. Capture-only states behind a build-time flag

Some states a fresh device cannot reach on its own: a co-parent on the board,
a synced account, a paid plan. Render those through a flag that is compiled
into a local capture build only, and feed the real component fixed inputs.

```ts
// lib/captureDemo.ts
export const CAPTURE_DEMO = process.env.EXPO_PUBLIC_CAPTURE_DEMO === 'true';
export const CAPTURE_PARTNER = { userId: 'capture-demo-partner', displayName: 'Alex' } as const;
```

- Expo inlines `EXPO_PUBLIC_*` variables into the JS bundle when it is built,
  so a flag set only on the local capture build is absent from every store
  build. Set it on that build command alone: never in an `eas.json` profile,
  the EAS environment or a `.env` file, because EAS builds inline the `.env`
  files they upload.
- The component still renders through its real view, so the pixels are the
  ones users see. Do not draw a screen, mock a screenshot or edit pixels.
- Native apps: the same idea with a build configuration or a launch argument
  that only the capture scheme sets.
- Use a release-like build, not a development client and never Expo Go:
  dev menus, debug banners and slower rendering all end up in the shot.

## 4. Status bar: 9:41, full signal, full battery

iOS, after every boot (the override does not survive a reboot):

```bash
xcrun simctl status_bar "$UDID" override --dataNetwork wifi --wifiBars 3 --cellularBars 4 \
  --batteryState discharging --batteryLevel 100
xcrun simctl status_bar "$UDID" override --time 2026-10-15T06:41:00.000Z
```

Set the time in its own call, as an ISO date in UTC with milliseconds, chosen
so it reads 09:41 in the simulator's time zone on the reference date (the
simulator follows the Mac's zone, daylight saving included). Check it with
`xcrun simctl status_bar "$UDID" list`. iPad
prints the date beside the time: a bare `--time 9:41` leaves today's date,
and the time passed together with the other flags has shown the right day of
the month with the wrong weekday.

Android, with SystemUI demo mode:

```bash
adb -s "$serial" shell settings put global sysui_demo_allowed 1
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command enter
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command battery -e level 100
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command battery -e plugged false
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command network -e wifi show -e level 4 -e fully true
adb -s "$serial" shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
```

## 5. Localised captures: switch the device, not the app

For a per-language set, change the simulator's own language and region,
reboot it, and launch the app with no language arguments.

```bash
xcrun simctl spawn "$UDID" defaults write -g AppleLanguages -array de
xcrun simctl spawn "$UDID" defaults write -g AppleLocale -string de_DE
xcrun simctl shutdown "$UDID"; xcrun simctl boot "$UDID"; xcrun simctl bootstatus "$UDID" -b
# reapply the status bar override from section 4, then
xcrun simctl launch "$UDID" <bundle-id>
```

`-AppleLanguages` and `-AppleLocale` launch arguments switch the app only.
The status bar, keyboard and other system UI keep the device language, so a
Greek screenshot says "Wed 30 Sep" in its status bar, and on iPad that date
sits in plain view. On Android, set the emulator's system language (Settings >
System > Languages) rather than only the app's per-app language, for the same
reason.

Two side effects to plan for:

- The hardware keyboard follows the system language, and text typed through
  `simctl` or automation arrives as US key codes, so a Latin name typed on a
  Greek or AZERTY layout comes out remapped. Type one character at a time and
  read the field back, or seed the text instead of typing it.
- Longer translations wrap onto more lines and push everything below them
  down. Anything that crops a region out of a capture (a lifted card in the
  editorial set) needs its box checked per language.

## 6. A fixed locale for published renders

The opposite case: when an app renders its own images offscreen (a macOS
app's snapshot mode, a share card, a widget preview) for a website or a
launch gallery, pass an explicit locale (`-AppleLocale en_US -AppleLanguages
'(en-US)'`) and write the command down next to the assets. Formatters follow
the machine's region, so a developer Mac set to a European region publishes
"59,11 GB" on an English page, and nothing looks wrong while you make it.
Launch arguments are right here because there is no status bar in the image
to give the device language away.

## 7. Check the smallest device in the longest locale

Before the set ships, and after any layout fix, open every captured screen on
the smallest supported device (iPhone SE or a small Android profile) in the
locale with the longest strings (often German or Greek). A layout that fits
on the 6.9" in English can push a primary button off screen there. Where you
can, assert it: measure the critical element's frame against the screen
height in a UI test rather than trusting a screenshot of the part you looked
at. A revert to a "last known good" layout needs the same check.

## 8. Shoot and read back

- Screenshots: `xcrun simctl io "$UDID" screenshot <file>.png` for the full
  device, status bar included, or `adb -s "$serial" exec-out screencap -p >
  <file>.png`. Do not crop at capture time. The editorial set and the video
  both crop from the full-device master.
- Recordings: `xcrun simctl io "$UDID" recordVideo --codec=h264 <file>.mp4`.
  simctl writes frames only when the screen changes, so its timestamps are
  uneven: retime the file onto a constant frame rate before choosing any cut
  point (`app-promo-video` covers this).
- Drive the app with Maestro or the platform UI test runner, using
  accessibility identifiers and state-based waits, not coordinates and
  sleeps. When an automated step fails with "not visible", open the failure
  screenshot before touching the selector: it often shows a real bug on a
  fresh install.
- **Read every capture.** Open each PNG and check: the right locale in the
  app and the status bar, 9:41, the demo data and dates, no keyboard unless
  the shot needs one, no system sheet, no other app's activity or
  notification. A command that exited 0 is not a reviewed capture.
- Record what you shot: device name and UDID, build, locale, reference date,
  and the command. A recapture means new pixels; a re-seed or a manifest
  bump alone is not one.

## 9. Hand off

- Store screenshots go to `editorial-store-screenshots` as
  `captures/<lang>/NN.png` at the device's native size, one folder per
  locale, the same file names in every locale.
- Recordings go to `app-promo-video` as untouched full-device masters, with
  the shot list and the reference date.
- Every other device's set (iPad, foldable, Play) is built from the set
  already approved for the primary device. Capture the same story there,
  not whatever the nearest older renderer produces.

## Done checklist

- [ ] Every shot ran on a device created for this app, resolved by name.
- [ ] Demo data seeded on the device or a capture account, never production.
- [ ] Capture-only states come from a flag that no store build profile sets.
- [ ] Status bar reads 9:41 with full signal and battery in every capture.
- [ ] Each locale was captured with the device's system language switched.
- [ ] The smallest device in the longest locale was checked.
- [ ] Every PNG and clip was opened and read, not only produced.
