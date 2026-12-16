# iOS — simulators, sizes, and the `simctl` surface

Confidence marks: `[verified]` / `[snippet]` / `[unverified]` as defined in SKILL.md.

---

## Simulator → native pixel size

Logical points × scale = native px; simulator screenshots come out at native px.

**Read the confidence column.** Only the *target* dimensions are verified (they come from Apple's
screenshot specification page, fetched 2026-08-05). The device-name → pixel mapping is secondary
source or points-×-scale arithmetic, and Xcode renames and retires simulators every release.

| Simulator device name | Native px (portrait) | Fills which slot | Confidence |
| :--- | :--- | :--- | :--- |
| `iPhone 17 Pro Max` | 1320 × 2868 | 6.9" (alt) | `[snippet]` |
| `iPhone 16 Pro Max` | 1320 × 2868 | 6.9" (alt) | `[snippet]` |
| `iPhone Air` | 1260 × 2736 | 6.9" (**primary**) | `[snippet]` |
| `iPhone 16 Plus` / `iPhone 15 Pro Max` / `iPhone 15 Plus` / `iPhone 14 Pro Max` | 1290 × 2796 | 6.9" (alt) | `[snippet]` + arithmetic (430 × 932 @3x) |
| `iPhone 14 Plus` / `iPhone 13 Pro Max` | 1284 × 2778 | 6.5" (primary) | `[unverified]` (428 × 926 @3x) |
| `iPhone 16 Pro` / `iPhone 15 Pro` / `iPhone 16` / `iPhone 15` / `iPhone 14 Pro` | 1179 × 2556 | 6.3" | `[unverified]` (393 × 852 @3x) |
| `iPhone 14` / `iPhone 13` / `iPhone 12` | 1170 × 2532 | 6.1" | `[unverified]` (390 × 844 @3x) |
| `iPhone SE (3rd generation)` | 750 × 1334 | 4.7" | `[unverified]` (375 × 667 @2x) |
| `iPad Pro 13-inch (M4)` / `(M5)` | 2064 × 2752 | 13" (**primary**) | `[unverified]` (1032 × 1376 @2x) |
| `iPad Pro (12.9-inch) (6th generation)` | 2048 × 2732 | 13" (alt) / 12.9" | `[unverified]` (1024 × 1366 @2x) |
| `iPad Pro 11-inch (M4)` | 1668 × 2420 | 11" (alt) | `[unverified]` |

**Verify empirically on the first capture of every release cycle:**

```bash
xcrun simctl boot "iPhone 17 Pro Max"
xcrun simctl io booted screenshot /tmp/probe.png
sips -g pixelWidth -g pixelHeight /tmp/probe.png
```

If a name in the table is absent from `xcrun simctl list devices available`, it is not installed —
do not silently substitute a different class. Pick another device that lands on the *same* slot.

**Recommended minimal set:** `iPhone 17 Pro Max` (→ 1320 × 2868, 6.9") plus
`iPad Pro 13-inch (M4)` (→ 2064 × 2752, 13"). That satisfies both REQUIRED App Store slots.

---

## `simctl` command surface

```bash
xcrun simctl list devices                 # all devices, grouped by runtime
xcrun simctl list devices available       # only devices with an installed runtime
xcrun simctl list devicetypes
xcrun simctl list runtimes

xcrun simctl boot "iPhone 17 Pro Max"
xcrun simctl bootstatus "iPhone 17 Pro Max" -b    # block until booted
open -a Simulator                                  # only if you want the window visible
xcrun simctl shutdown all
xcrun simctl erase all                             # factory reset — the determinism lever
```

`list`, `boot`, `shutdown`, `erase`, `install`, `launch`, `spawn`, `openurl`, `privacy`, `addmedia`
are `[verified]` against a third-party simctl reference (a strong secondary, not Apple).
`bootstatus` and `open -a Simulator` are `[unverified]`. Confirm the whole surface with
`xcrun simctl help`.

You can pass a device **name** in place of a UDID, and the keyword `booted` for the currently
booted device `[unverified]`, though it appears in every documented `status_bar` example.

### Capture

```
simctl io <UDID> screenshot  [--type png|jpeg|tiff|bmp|gif] [--mask ignored|alpha|black] <path>
```

`[verified]` for the syntax. Flag semantics `[snippet]`:

- `--type` — `png` is the default.
- `--mask` — `ignored` saves the unmasked framebuffer; `alpha` is unsupported and renders black;
  `black` masks with black. **Always `ignored`** — the App Store rejects alpha channels `[verified]`.
- `--display` on iOS — `internal` or `external`.

### Status bar

```
simctl status_bar <UDID> <override|clear> [flags]
```

Syntax `[verified]`. Flag values below are `[snippet]` — consistent across four independent
secondary sources, but confirm with `xcrun simctl help status_bar`:

| Flag | Values |
| :--- | :--- |
| `--time` | string, e.g. `"9:41"` |
| `--dataNetwork` | `hide`, `wifi`, `3g`, `4g`, `lte`, `lte-a`, `lte+`, `5g`, `5g+`, `5g-uc`, `5g-uwb` |
| `--wifiMode` | `searching`, `failed`, `active` |
| `--wifiBars` | 0–3 |
| `--cellularMode` | `notSupported`, `searching`, `failed`, `active` |
| `--cellularBars` | 0–4 |
| `--operatorName` | string; `""` for a clean bar |
| `--batteryState` | `charging`, `charged`, `discharging` |
| `--batteryLevel` | 0–100 |

**Overrides are per-device and cleared on reboot.** Re-apply after every `boot`, before every
capture run. `fastlane snapshot` can do this for you with `override_status_bar(true)` `[verified]`.

### Appearance and content size

```bash
xcrun simctl ui booted appearance dark      # or: light
xcrun simctl ui booted content_size <size>
```

Both `[unverified]` — the simctl reference fetched during recon did not include the `ui` verb at
all. Confirm with `xcrun simctl help ui`. `fastlane snapshot`'s `dark_mode` option `[verified]` is
the safer route inside an automated run.

### Permissions and media

```bash
xcrun simctl privacy <UDID> grant <service> <bundle-id>
xcrun simctl addmedia <UDID> photo.jpg
```

`[verified]` for existence. Grant every permission the flows touch **before** capturing, or a system
alert lands in the middle of a screenshot.
