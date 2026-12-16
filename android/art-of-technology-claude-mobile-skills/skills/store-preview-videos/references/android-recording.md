# Android — `adb shell screenrecord`

Play accepts **no uploaded video file** — its promo video is a YouTube URL. Android screen recording
is therefore for producing footage you will publish to YouTube, or for any other use. Confidence
marks as defined in SKILL.md.

---

## Basic use

```bash
# Record, then pull
adb shell screenrecord --bit-rate 12000000 --time-limit 30 /sdcard/demo.mp4
# ... interact with the device ...  Ctrl+C to stop early
adb pull /sdcard/demo.mp4 ./demo.mp4
adb shell rm /sdcard/demo.mp4

# Force an output size (letterboxes or crops; it does not re-render the UI at that size)
adb shell screenrecord --size 1080x1920 --bit-rate 12000000 --time-limit 30 /sdcard/demo.mp4

# Target a specific device
adb -s emulator-5554 shell screenrecord --time-limit 30 /sdcard/demo.mp4
```

There is no reliable `exec-out` streaming form across versions — write to `/sdcard`, then `adb pull`
`[unverified]`.

---

## Flags

All `[verified: https://developer.android.com/tools/adb]` unless marked.

| Flag | Meaning |
| :--- | :--- |
| `--size WIDTHxHEIGHT` | Video size, e.g. `1280x720`. Default is the device's native display resolution, or `1280x720` if native is not supported. |
| `--bit-rate RATE` | Video bit rate. The docs describe it "in megabits per second" but the documented example passes raw bits (`--bit-rate 6000000`). **Pass bits per second.** Default 20 Mbps. |
| `--time-limit TIME` | Max recording time in **seconds**. Default *and maximum* **180**. |
| `--rotate` | Rotate output 90°. Marked experimental. |
| `--verbose` | Log info to the command line. |
| `--bugreport` | Overlay with timestamp and frame info. `[unverified]` — real and widely used, but **absent from the flag table on the official page**. Confirm with `adb shell screenrecord --help`. Never leave it on for a published video. |
| `--help` | Print syntax and options. |

---

## Hard limits

`[verified: same page]`

- **Max duration 180 s (3 minutes).** For longer footage, record several clips and join them with
  ffmpeg `concat` — see `ffmpeg-video.md`.
- **Audio is not recorded.** Add narration or music in post.
- **Screen rotation during recording is not supported.** Decide the orientation before you start.
- Records at **device resolution** by default. The AVD or handset is what determines the output
  size; `--size` letterboxes or crops rather than re-rendering the UI, so prefer a device whose
  native resolution is already what you want.

---

## Clean frame before recording

Same preparation as screenshots — see the `store-screenshots` skill
(`skills/store-screenshots/references/android-devices.md`) for the verified command surface. The
short version:

```bash
# Animations off  [unverified keys — check `adb shell settings list global | grep animation`]
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0

# SystemUI demo mode  [verified: AOSP demo_mode.md]
adb shell settings put global sysui_demo_allowed 1
adb shell am broadcast -a com.android.systemui.demo -e command enter
adb shell am broadcast -a com.android.systemui.demo -e command clock -e hhmm 0941
adb shell am broadcast -a com.android.systemui.demo -e command battery -e level 100 -e plugged false
adb shell am broadcast -a com.android.systemui.demo -e command network -e wifi show -e level 4
adb shell am broadcast -a com.android.systemui.demo -e command notifications -e visible false

# ... record ...

adb shell am broadcast -a com.android.systemui.demo -e command exit
```

Note the trade-off for video: with animations disabled the UI is deterministic but transitions look
abrupt. For a *promo* video, leave animation scales at `1` and instead rely on demo mode for the
status bar. Disable animations only for regression-style captures.

Demo mode is certified only on Nexus and Pixel devices — Google states the commands "might not work
on all devices" `[verified]`.

---

## Driving the app while recording

Recording and interaction are independent processes. Start the recording in the background, run a
Maestro flow against the device, then stop:

```bash
adb shell screenrecord --time-limit 60 /sdcard/demo.mp4 &
REC=$!
maestro test flows/demo.yaml -p android
adb shell pkill -INT screenrecord     # SIGINT so the container is finalised  [unverified]
wait $REC
adb pull /sdcard/demo.mp4 ./demo.mp4
```

`screenrecord` needs a clean interrupt to write a valid MP4 container; killing it with `SIGKILL`
produces a truncated, unplayable file `[unverified]`. Verify with `ffprobe` immediately after
pulling.

Maestro also has in-flow `startRecording` / `stopRecording` commands with fields `path`, `label`,
`optional` `[verified: maestro-orchestra YamlFluentCommand.kt]`, which save `.mp4` `[snippet]`. Note
that `maestro record` (the CLI subcommand) is a **different thing** — it renders a stylised
1920 × 1080, 25 fps demo video `[verified: RecordCommand.kt]`, not a raw device capture, and is the
wrong tool for a store asset.

---

## Multi-clip capture past the 180 s cap

```bash
for i in 1 2 3; do
  adb shell screenrecord --time-limit 180 --bit-rate 12000000 /sdcard/part$i.mp4
  adb pull /sdcard/part$i.mp4 ./part$i.mp4
  adb shell rm /sdcard/part$i.mp4
done

printf "file '%s'\n" part1.mp4 part2.mp4 part3.mp4 > concat.txt
ffmpeg -f concat -safe 0 -i concat.txt -c copy full.mp4
```

`-c copy` only works when every clip shares codec, resolution, and frame rate — which they will if
they came off the same device with the same flags. Otherwise re-encode. `[unverified]` as a command
line; verify the result with `ffprobe`.
