# ffmpeg cookbook — store video assets

**Confidence:** the filter *options* used below are `[verified]` from FFmpeg's own source
(`libavfilter/vf_pad.c`, `libavfilter/vf_scale.c`) — `pad` takes `w`, `h`, `x`, `y`, `color`, `eval`,
`aspect` with variables `in_w`/`iw`, `in_h`/`ih`, `out_w`/`ow`, `out_h`/`oh`; `scale` takes
`force_original_aspect_ratio` with `disable` (default) / `decrease` / `increase`, plus
`force_divisible_by`. **Every assembled command line here is `[unverified]`** — none were executed
during recon. Run each once and check the output with `ffprobe`.

---

## Trim

```bash
# Fast, keyframe-accurate: seek BEFORE -i, no re-encode
ffmpeg -ss 00:00:03 -t 25 -i in.mov -c copy out.mov

# Frame-accurate: seek AFTER -i, re-encodes
ffmpeg -i in.mov -ss 00:00:03 -t 25 -c:v libx264 -pix_fmt yuv420p -an out.mp4
```

Apple requires **15–30 s** `[verified]`, so `-t 25` is a safe default that leaves headroom for a
frame-rate change. Play previews are YouTube links, so no trim spec applies there.

If the source is shorter than 15 s, record more footage. Do not loop or freeze-frame to pad the
duration — it reads as filler.

---

## Normalise frame rate

```bash
# Filter form — inserts/drops frames to hit an exact constant rate. Use for variable-frame-rate
# sources, which screen recordings usually are.
ffmpeg -i in.mp4 -vf "fps=30" -c:v libx264 -pix_fmt yuv420p out.mp4

# Output-option form — coarser
ffmpeg -i in.mp4 -r 30 -c:v libx264 -pix_fmt yuv420p out.mp4
```

Apple caps previews at **30 fps** `[verified]`. A 60 fps simulator capture will be rejected or
silently re-encoded; do it yourself so you can inspect the result.

---

## Hit an exact resolution

### Crop to fill (no bars) — the right choice for App Store previews

```bash
ffmpeg -i in.mov \
  -vf "scale=886:1920:force_original_aspect_ratio=increase,crop=886:1920,setsar=1" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -an out.mp4
```

`increase` overshoots the target box, then `crop` takes the centre. Correct when the aspect delta is
tiny: 1320 × 2868 is 1 : 2.173 and 886 × 1920 is 1 : 2.167 — a 0.3 % difference, invisible. Black
bars in a phone-shaped preview look like a bug.

### Pad to fit (letterbox) — when the delta is large

```bash
ffmpeg -i in.mov \
  -vf "scale=886:1920:force_original_aspect_ratio=decrease,\
pad=886:1920:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -an out.mp4
```

`decrease` guarantees the scaled image never exceeds the box; `pad=...:(ow-iw)/2:(oh-ih)/2` centres
it. Set `color` to the app's background rather than black when the app is light.

### Only one side fixed

```bash
ffmpeg -i in.mov -vf "scale=1080:-2" -c:v libx264 -pix_fmt yuv420p out.mp4
```

`-2` rounds the computed dimension to the nearest even number. **H.264 requires even dimensions**;
`-1` preserves aspect exactly but can produce an odd value and fail.

### Why `setsar=1`

A non-square sample aspect ratio makes players stretch the frame even though the stored pixel
dimensions are correct. Always append `setsar=1` after scaling or padding.

---

## Convert to an App-Store-ready H.264 file

```bash
ffmpeg -i recording.mov \
  -c:v libx264 -profile:v high -level 4.0 -preset slow -crf 18 \
  -pix_fmt yuv420p -r 30 \
  -movflags +faststart \
  -an \
  preview.mp4
```

Or with an explicit bit rate inside Apple's stated 10–12 Mbps target `[verified]`:

```bash
  -b:v 11M -maxrate 12M -bufsize 24M
```

- `-profile:v high -level 4.0` matches Apple's "up to High Profile Level 4.0" `[verified]`.
- `-pix_fmt yuv420p` is mandatory — it is also what guarantees no alpha channel.
- `-movflags +faststart` moves the moov atom to the front so the file streams.
- `.mov`, `.m4v`, and `.mp4` are all accepted extensions `[verified]`.

### ProRes 422 HQ, if you prefer Apple's other accepted codec

```bash
ffmpeg -i recording.mov -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le -r 30 -an preview.mov
```

`-profile:v 3` is ProRes 422 HQ. Apple accepts **HQ only** and expects VBR ~220 Mbps in a `.mov`
`[verified]`. Files are large — check against the 500 MB cap.

---

## Audio

Apple's audio spec, when a track is present `[verified]`: stereo; 256 kbps AAC for H.264; 44.1 kHz
or 48 kHz; all tracks enabled.

```bash
# Strip audio entirely, no re-encode of the video
ffmpeg -i in.mp4 -c copy -an out.mp4

# Keep audio, conform it to Apple's spec
ffmpeg -i in.mov -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 256k -ac 2 -ar 48000 -movflags +faststart out.mp4

# Replace the audio with a music/voiceover track, cut to the video length
ffmpeg -i video.mp4 -i voiceover.wav -map 0:v:0 -map 1:a:0 -shortest \
  -c:v copy -c:a aac -b:a 256k -ac 2 -ar 48000 out.mp4

# Add a SILENT conforming stereo track (use only if an upload is rejected for having no audio)
ffmpeg -i video.mp4 -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=48000 \
  -map 0:v:0 -map 1:a:0 -shortest -c:v copy -c:a aac -b:a 256k out.mp4
```

Whether Apple **requires** an audio track is `[unverified]` — the spec describes audio properties
without stating that a track is mandatory, and previews autoplay muted. Ship silent first; add the
`anullsrc` track only if rejected.

---

## Concatenate clips

```bash
printf "file '%s'\n" part1.mp4 part2.mp4 part3.mp4 > concat.txt
ffmpeg -f concat -safe 0 -i concat.txt -c copy full.mp4
```

`-c copy` requires identical codec, resolution, and frame rate across the inputs — true for clips
from the same device with the same flags. Otherwise drop `-c copy` and let it re-encode.

Useful for Android, where `screenrecord` caps a single clip at 180 s `[verified]`.

---

## Verify — run this before every upload

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,pix_fmt,codec_name,profile,level,duration \
  -of default=noprint_wrappers=1 out.mp4

# audio stream, if any
ffprobe -v error -select_streams a:0 \
  -show_entries stream=codec_name,channels,sample_rate,bit_rate \
  -of default=noprint_wrappers=1 out.mp4

# file size
ls -lh out.mp4
```

For an iPhone 6.9" preview expect: `886`, `1920`, `30/1`, `yuv420p`, `h264`, profile `High`,
level `40`, duration between 15 and 30, and the file well under 500 MB.

Stores reject on exact numbers. Measuring takes two seconds; a rejected submission costs a review
cycle.
