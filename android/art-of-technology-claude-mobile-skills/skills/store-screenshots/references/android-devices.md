# Android — AVDs, device profiles, and the capture surface

Confidence marks: `[verified]` / `[snippet]` / `[unverified]` as defined in SKILL.md.

---

## SDK packages

```bash
sdkmanager --list
sdkmanager --licenses
sdkmanager "platform-tools" "emulator" "platforms;android-36" "build-tools;36.0.0"
sdkmanager "system-images;android-34;google_apis;x86_64"
```

`[verified: https://developer.android.com/tools/sdkmanager]` — syntax is
`sdkmanager packages [options]`; documented options include `--list [--newer]`, `--install`,
`--uninstall`, `--update`, `--licenses`, `--sdk_root=path`, `--channel`, `--include_obsolete`,
`--verbose`, `--proxy*`, `--no_https`, `--package_file=<file>`.

---

## Creating AVDs

Official syntax `[verified: https://developer.android.com/tools/avdmanager]`:

```
avdmanager create avd -n name -k "sdk_id" [-c {path|size}] [-f] [-p path]
avdmanager list [target|device|avd] [-c]
```

- `-n name` (required) — AVD name
- `-k "sdk_id"` (required) — system-image package id, quoted
- `-c {path|size}` — SD card image path or size (`1000M`, `512K`)
- `-f` — force overwrite an existing AVD of the same name
- `-p path` — where the AVD directory is created (default `~/.android/avd/`)
- `-c` on `list` — compact, script-friendly output

**Documented discrepancy:** the official page's option list for `create avd` does **not** include
`-d`/`--device` or `--abi` `[verified — by absence]`. In practice
`avdmanager create avd --device <id>` is how you pick a hardware profile `[snippet]`. Because the
flag is undocumented *and* profile ids differ between SDK versions `[snippet]`, always enumerate
first and pass an id that came out of real output:

```bash
avdmanager list device -c        # compact: one id per line
avdmanager create avd -n store_phone  -k "system-images;android-34;google_apis;x86_64" -d pixel_7 -f
avdmanager create avd -n store_tablet -k "system-images;android-34;google_apis;x86_64" -d pixel_tablet -f
```

If `-d` is rejected by the local `avdmanager`, fall back to creating a plain AVD and forcing the
resolution with `wm size`/`wm density` (below), and re-measure the output.

### Play slot → AVD profile

Every row here is `[snippet]` or `[unverified]`. **Reconcile against `avdmanager list device`
output at runtime — do not hardcode.**

| Play slot | Candidate profile id | Typical native px | Confidence |
| :--- | :--- | :--- | :--- |
| Phone | `pixel_7` / `pixel_8` / `pixel_6` | 1080 × 2400 | `[unverified]` |
| Phone (16:9, safest for Play's 2:1 ratio cap) | `pixel_2` | 1080 × 1920 | `[unverified]` |
| 7" tablet | `Nexus 7` (2013) — id often `Nexus 7 2013` | 1200 × 1920 | `[unverified]` |
| 10" tablet | `pixel_tablet` | 2560 × 1600 (landscape-native) | `[unverified]` |
| 10" tablet, portrait 1800 × 2560 | generic `10.1in WXGA (Tablet)`, or `wm size 1800x2560` | 1800 × 2560 | `[unverified]` |

Note the trap: a 1080 × 2400 phone capture is 2.22:1, which **breaks Play's "longer side ≤ 2 ×
shorter side" rule** `[snippet]`. Prefer a 16:9 profile, or pad — see `ffmpeg-images.md`.

---

## Booting headless

```bash
emulator -avd store_phone \
  -no-window \
  -gpu swiftshader_indirect \
  -no-audio \
  -no-boot-anim \
  -no-snapshot \
  -port 5554 &

adb wait-for-device
adb shell 'while [[ -z $(getprop sys.boot_completed) ]]; do sleep 1; done'
adb shell input keyevent 82   # dismiss keyguard
```

Flags `[verified: https://developer.android.com/studio/run/emulator-commandline]`:

- `-avd <name>` — which AVD to launch (`emulator @Name` is the shorthand)
- `-no-window` — no graphical window; for servers with no display
- `-gpu swiftshader_indirect` — software rendering, the right choice for CI
- `-no-audio` (alias `-noaudio`)
- `-no-snapshot` — disables Quick Boot entirely, neither loading nor saving state (use for determinism)
- `-no-boot-anim` — faster boot
- `-port <port>` — console/adb port, default 5554
- `-skin` and `-read-only` are documented as **deprecated**

`adb wait-for-device` and the `sys.boot_completed` poll are `[unverified]` in exact form, though
both are standard practice.

---

## Capturing

```bash
adb exec-out screencap -p > shot.png                    # stream PNG straight to the host
adb -s emulator-5554 exec-out screencap -p > shot.png   # when several devices are attached

# On-device variant
adb shell screencap /sdcard/screen.png
adb pull /sdcard/screen.png ./shot.png
adb shell rm /sdcard/screen.png
```

`[verified: https://developer.android.com/tools/adb]` — `screencap filename`; omitting `filename`
writes to stdout, `-p` selects PNG; `exec-out` exists specifically to get **raw binary** out without
the shell's text processing. The specific failure `exec-out` avoids — `adb shell` turning `\n` into
`\r\n` and corrupting the PNG — is `[unverified]`, but the raw-data purpose is documented.

`screencap` always captures at the device's **current framebuffer resolution** `[unverified as
stated, but a direct consequence of how it works]`. The AVD choice is the output size. Do not
upscale afterwards.

---

## Forcing a resolution

```bash
adb shell wm size                 # print physical + override size
adb shell wm density
adb shell wm size 1080x1920
adb shell wm density 420
# ALWAYS restore:
adb shell wm size reset
adb shell wm density reset
```

`[snippet]` — consistent across several secondary sources but **not** on any Google page fetched
during recon. Confirm with `adb shell wm help`.

Caveats `[snippet]`: overriding size or density can visually break the launcher and status bar and
sometimes needs a reboot or a `reset` to recover; apps may not re-layout until restarted. Prefer a
correctly-sized AVD — `wm size` changes the framebuffer while keeping the panel's real DPI
relationship, which can render the UI at a wrong visual scale.

---

## SystemUI demo mode

Android Studio's docs: demo mode "makes it easier to take clean screenshots by displaying a generic,
preset notification bar that doesn't show notifications or low battery warnings." Quoted caveat:
"The `adb` demo mode commands might not work on all devices because they are not verified during
Android certification testing. They're only verified to work on Nexus and Pixel devices."
`[verified: https://developer.android.com/studio/debug/dev-options]`

```bash
adb shell settings put global sysui_demo_allowed 1
adb shell am broadcast -a com.android.systemui.demo -e command enter
adb shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941
adb shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false
adb shell am broadcast -a com.android.systemui.demo -e command network -e wifi show -e level 4
adb shell am broadcast -a com.android.systemui.demo -e command network -e mobile show -e datatype lte -e level 4
adb shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false
# ... capture ...
adb shell am broadcast -a com.android.systemui.demo -e command exit
```

Command surface `[verified: AOSP packages/SystemUI/docs/demo_mode.md]`:

- Action `com.android.systemui.demo`; `command enter` / `command exit`
- `command clock -e hhmm <HHMM>`
- `command battery` — `level` (0–100), `plugged` (true/false), `powersave`
- `command network` — `airplane`, `wifi`, `mobile`, `satellite`, `carriernetworkchange`, `sims`,
  `nosim`; mobile `datatype` values `1x`, `3g`, `4g`, `e`, `g`, `h`, `lte`, `roam`
- `command status` — `volume`, `bluetooth`, `location`, `alarm`, `sync`, `tty`, `eri`, `mute`,
  `speakerphone`
- `command notifications -e visible <true|false>`
- `command bars -e mode <opaque|...>`

---

## Animations

```bash
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
# restore
adb shell settings put global window_animation_scale 1
adb shell settings put global transition_animation_scale 1
adb shell settings put global animator_duration_scale 1
```

The three keys are `[unverified]` — the developer-options page confirms the settings exist and
describes them but gives **no adb syntax** `[verified]`. Check with
`adb shell settings list global | grep animation`.

`fastlane screengrab` sidesteps this per-run: it passes `--no-window-animation` to `am instrument`
on every run `[verified: screengrab runner.rb]`.
