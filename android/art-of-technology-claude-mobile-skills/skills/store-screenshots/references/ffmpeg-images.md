# ffmpeg — hitting an exact screenshot resolution, and stripping alpha

Post-processing is the **fallback**, not the plan. Capture at the target size whenever a device or
AVD can produce it. Use these recipes when the capture is off-spec and recapturing is not practical.

**Confidence:** the filter *options* used below are `[verified]` from FFmpeg's own source
(`libavfilter/vf_pad.c`, `libavfilter/vf_scale.c`): `pad` takes `width`/`w`, `height`/`h`, `x`, `y`,
`color`, `eval`, `aspect`, with expression variables `in_w`/`iw`, `in_h`/`ih`, `out_w`/`ow`,
`out_h`/`oh`; `scale` takes `force_original_aspect_ratio` with values `disable` (default),
`decrease`, `increase`, plus `force_divisible_by`. **The assembled command lines are
`[unverified]`** — none were executed during recon. Dry-run each once and check with `ffprobe`.

---

## Never upscale

Both stores reject or degrade upscaled art, and it is visible. If a capture is smaller than the
target slot, fix the device, not the file. Padding a correctly-rendered capture out to a larger box
is acceptable; interpolating it larger is not.

---

## Fit into an exact W×H without distortion (letterbox/pad)

```bash
ffmpeg -i shot.png \
  -vf "scale=1320:2868:force_original_aspect_ratio=decrease,\
pad=1320:2868:(ow-iw)/2:(oh-ih)/2:color=#0B0B0F" \
  -pix_fmt rgb24 out.png
```

- `force_original_aspect_ratio=decrease` guarantees the scaled image never exceeds the box.
- `pad=...:(ow-iw)/2:(oh-ih)/2` centres it — `ow`/`oh` are the pad output, `iw`/`ih` the
  already-scaled input.
- **Set `color` to the app's own background colour**, not the default black. A black bar under a
  white app reads as a broken screenshot.
- `-pix_fmt rgb24` — **not** `rgba`. The App Store rejects alpha channels `[verified]` and Play
  requires 24-bit PNG without alpha `[snippet]`.

## Fill the frame instead (crop, no bars)

```bash
ffmpeg -i shot.png \
  -vf "scale=1320:2868:force_original_aspect_ratio=increase,crop=1320:2868" \
  -pix_fmt rgb24 out.png
```

`increase` overshoots the box, then `crop` takes the centre. Use this only when the aspect delta is
small — otherwise you will crop content out of the frame. Check the delta before choosing:

```bash
python3 -c "print(1080/2400, 1080/1920)"   # 0.450 vs 0.5625 — far apart, do NOT crop
```

## Play's 2:1 ratio cap

Play requires the longer side to be at most **2 ×** the shorter side `[snippet]`. A 1080 × 2400
phone capture is 2.22:1 and can be rejected. Pad the short axis rather than cropping the long one:

```bash
# 1080x2400 -> 1200x2400 (exactly 2:1), app-background bars left and right
ffmpeg -i shot.png \
  -vf "pad=1200:2400:(ow-iw)/2:0:color=#0B0B0F" \
  -pix_fmt rgb24 out.png
```

Better still: recapture on a 16:9 profile (1080 × 1920), which is inside every Play constraint.

## Only one side fixed

```bash
ffmpeg -i shot.png -vf "scale=1080:-2" -pix_fmt rgb24 out.png
```

`-2` rounds the computed dimension to the nearest even number. `-1` preserves aspect exactly but can
produce an odd value, which some encoders reject — `-2` is the safe form.

## JPEG output for Play (8 MB cap)

```bash
ffmpeg -i shot.png -pix_fmt yuvj420p -q:v 2 out.jpg
```

Play accepts JPEG or 24-bit PNG up to 8 MB each `[snippet]`. PNG is preferred for UI screenshots —
only switch to JPEG when a PNG exceeds the cap.

---

## Verify every file before upload

Stores reject on exact pixel counts and on the presence of an alpha channel. Measure, don't assume.

```bash
# dimensions + pixel format in one line
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,pix_fmt \
  -of default=noprint_wrappers=1 out.png
```

Expect `pix_fmt=rgb24` (or `pal8`/`gray` — anything **without** `a`). `rgba`, `rgb32`, `ya8`, and
`pal8` with a transparent palette entry all mean an alpha channel is present.

macOS alternative:

```bash
sips -g pixelWidth -g pixelHeight -g hasAlpha out.png
```

Batch check a whole directory:

```bash
for f in fastlane/screenshots/en-US/*.png; do
  printf '%s\t' "$f"
  ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height,pix_fmt \
    -of csv=p=0:s=x "$f"
done
```

## Strip an alpha channel from an existing PNG

```bash
# flatten onto the app's background colour, keeping the exact dimensions
ffmpeg -i shot.png -vf "color=c=#0B0B0F:s=1320x2868[bg];[bg][0:v]overlay=0:0" \
  -pix_fmt rgb24 out.png
```

Simply re-encoding with `-pix_fmt rgb24` also drops the alpha channel, but composites against black
by default — use the overlay form when the app background is not black. `[unverified]` — test on one
file and inspect the result before batch-running it.
