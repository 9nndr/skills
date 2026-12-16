---
name: screenshots
description: Regenerate the full store screenshot set for both platforms at the exact pixel dimensions each slot accepts, from a reproducible device state — capture plan, determinism lock, simulator and emulator capture, measurement of every output, and delivery to the paths deliver and supply read. Never upscales a capture to reach a target size, and uploads nothing.
when_to_use: Use for "regenerate the screenshots", "make App Store screenshots", "Play Store screenshot sizes", "screenshots were rejected for the wrong dimensions", "add a locale to the screenshots", "we redesigned the home screen", or before any submission where the UI changed.
argument-hint: "[ios|android|both] [locales]"
arguments: platform locales
allowed-tools: Read Grep Glob
---

Produce the complete screenshot set at the exact pixel size each store slot demands, from a device state
that reproduces next release. Hand off to `store-screenshots`, which owns the mechanism.

Platform: `$platform` if given, otherwise both where both exist. Locales: `$locales` if given (comma-separated),
otherwise every locale already present in the metadata tree, defaulting to the project's default locale.

**The rule that overrides every convenience: never upscale a capture to reach a target size. Change the
device, not the pixels.**

## Preconditions

- **iOS** — macOS with Xcode and at least one installed simulator runtime. `xcrun simctl list devices
  available` lists only devices with a runtime; a device without one cannot boot. On Linux, the iOS half
  is impossible — say so and do the Android half.
- **Android** — the SDK with `emulator`, `avdmanager`, and platform-tools, plus a system image. Or a
  connected device.
- The app must be **installable and launchable** on the target device. Screenshots need a running app,
  which means a debug build at minimum.
- `ffmpeg` only if a capture needs padding or alpha stripping. Not needed for a correct capture.
- **No store credentials required.** This command is fully available in degraded mode.

## What it changes on disk

| Path | What |
| :--- | :--- |
| `fastlane/screenshots/<locale>/…` | iOS captures, at the paths `deliver` reads |
| `fastlane/metadata/android/<locale>/images/<type>Screenshots/` | Android captures, `<type>` ∈ `phone`, `sevenInch`, `tenInch`, `tv`, `wear` |
| `fastlane/Snapfile`, `fastlane/Screengrabfile` | If moving to the automated path |
| A UI test target / `SnapshotHelper.swift` | Only with permission — it touches the Xcode project |

It creates and boots simulators and AVDs, and may `pm clear` the app's data on the emulator. It does
**not** upload, and it does not touch store listings.

## Steps

### 1. Capture plan first — before touching a device

Emit it as a table and get it confirmed. Required slots come from what the app **actually declares**:

- iOS: read `TARGETED_DEVICE_FAMILY`. `1` is iPhone-only; the template default `1,2` declares iPad and
  makes iPad screenshots **required** in App Store Connect. If the app is not meant to be an iPad app,
  the cheaper fix is changing the family — flag that instead of capturing a set nobody wants.
- Android: phone only, or tablets / Wear / TV as well.
- Apple requires the **same screenshot size across all localizations**.

Minimum viable plan: iPhone 6.9" + iPad 13" for the App Store; phone + 7" + 10" for Play. Everything
beyond that is art direction, not compliance.

### 2. Lock determinism — before capturing, not after

Doing this after a bad run means recapturing everything. `skills/store-screenshots/references/determinism.md`:
seeded demo data, fixed clock, notifications off, animations off, a frozen device set, the same locale
handling every run.

Then the clean status bar — iOS `simctl status_bar override` (cleared on every reboot, so redo it after
each boot), Android SystemUI demo mode (only certified on Nexus and Pixel devices; check the first
capture visually).

### 3. Drive the app to each screen

A Maestro flow, so the shot list is a file rather than a memory —
`skills/store-screenshots/references/maestro-flows.md`. Capture with the **native** tool (`simctl io
screenshot`, `adb exec-out screencap`), not the driver's screenshot verb.

### 4. Capture

- iOS: `xcrun simctl io booted screenshot --type png --mask ignored`. **`--mask ignored` is not
  optional** — `alpha` and `black` put transparency or black into the rounded corners, and the App Store
  rejects alpha channels.
- Android: `adb exec-out screencap -p > 01_home.png`. `screencap` always captures at the current
  framebuffer resolution, so **the AVD choice is the output size.** Prefer a correctly-sized AVD over
  `wm size`, which changes the framebuffer while leaving the panel's DPI relationship intact and can
  render UI at the wrong visual scale.
- Device profile ids drift between SDK versions. Run `avdmanager list device -c` and pass an id from
  real output, never a hardcoded one.

### 5. Measure every file

```bash
sips -g pixelWidth -g pixelHeight -g hasAlpha 01_home.png     # macOS
ffprobe -v error -show_entries stream=width,height,pix_fmt -of default=noprint_wrappers=1 01_home.png
```

**Never report a screenshot as done without measuring it.** Wrong size or an alpha channel is a rejection
that costs a submission cycle, and both are visible in one command.

On a mismatch: change the device. Only pad — never upscale — and only when no device produces the size
(`skills/store-screenshots/references/ffmpeg-images.md`). Watch Play's "longer side ≤ 2 × shorter side" rule,
which a modern tall phone AVD violates natively.

### 6. Deliver to the right paths

- iOS: `fastlane/screenshots`, which `deliver` reads. Run `fastlane snapshot` once and read the **real**
  tree before wiring a script to it — the per-locale nesting is marked `[unverified]` in this plugin.
- Android: `fastlane/metadata/android/<locale>/images/<type>Screenshots/`. `supply` globs
  `*.{png,jpg,jpeg}` and orders **lexicographically**, so prefix numerically — `1_en-US.png`,
  `2_en-US.png` — or the order on the listing is not the order you intended.

### 7. Offer the automated path

Once the shot list stops changing, replace manual capture with `fastlane snapshot` / `screengrab` so the
whole set regenerates in one command next release —
`skills/store-screenshots/references/fastlane-setup.md`. Two defaults surprise people: snapshot's `headless`
and `concurrent_simulators` both default to **true**.

## Where it stops

- **At measured files on disk.** No upload. Pushing screenshots is `deliver`/`supply`, and `deliver`
  overwrites store metadata from local files — a separate, deliberate act.
- Before modifying the Xcode project (adding a UI test target, `SnapshotHelper.swift`) without asking.
- Before deleting or overwriting an existing screenshot set that a human may have hand-picked. Diff and
  ask.
- App preview **videos** are `/mobile-release:screenshots`' sibling, not this command — use
  `store-preview-videos`. The poster frame is human-only either way.

## Output

The plan, then the produced files with **measured** dimensions, then anything blocked.

```
### Capture plan
| Store | Slot | Target px | Device | Shots | Locales |
|---|---|---|---|---|---|
| App Store | iPhone 6.9" | 1320 × 2868 | iPhone 17 Pro Max | 5 | en-US, de-DE |
| App Store | iPad 13" | 2064 × 2752 | iPad Pro 13-inch (M4) | 5 | en-US, de-DE |
| Play | Phone | 1080 × 1920 | AVD store_phone (pixel_7) | 5 | en-US |

### Produced
fastlane/screenshots/en-US/iPhone 17 Pro Max-01Home.png       1320x2868  no alpha  OK
fastlane/metadata/android/en-US/images/phoneScreenshots/1_en-US.png  1080x2400  no alpha  MISMATCH

1080x2400 is pixel_7's native size, not the planned 1080×1920 — and at 2.22:1 it also breaks Play's
"longer side ≤ 2 × shorter side" rule. Recreating the AVD on a 16:9 profile (preferred) over padding.

### Blocked
- iPhone Air is not installed in this Xcode. Captured the 6.9" set on iPhone 17 Pro Max
  (1320 × 2868, the alternate size) — both are valid 6.9" uploads.

Not uploaded. Files are at the paths deliver and supply read.
```
