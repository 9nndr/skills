# Capturing stills and clips

The most expensive defect is the cheapest to prevent: an asset that is not
the right shape goes into a device frame, and every later step looks correct.

## The rule

A still that goes on a device screen is **exactly** the native capture size
of a device in your config. Not close, not scaled, not cropped and padded.
Confirm each device size against one real capture before authoring anything
against it.

## Why `contain` is the bug

A 19.5:9 bezel showing a 1206 x 1700 card under `object-fit: contain` renders
the card whole and fills the rest with black. It looks like a broken app.
Under `cover` it fills the screen and crops, which is right only when the
source is a full-device capture. So `cover` on a full-device capture is
correct, and `contain` on anything is a symptom. A marketing card used as a
screen gives itself away by having no status bar.

## Shooting

`store-capture` covers devices, seeding and status bars. For video:

- **Film the real app** from a release-like build. Redrawn or generated
  screens do not survive a hold frame. Never film Expo Go or a dev client.
- **Full device, not the content area.** Keep the status bar. A capture
  without 9:41 and the Dynamic Island cannot be zoomed later without losing
  the status bar.
- **Relaunch after seeding.** Pull-to-refresh does not reliably drop a client
  cache, and a stale screen is invisible until the hold.
- **Do not film sign-in.**
- **Freeze every date the app shows.** Pass a reference date; do not film
  against the calendar.
- **A recapture is new pixels.** A re-seed or a manifest bump alone is not
  one.

## Retime before you cut

`xcrun simctl io <udid> recordVideo` writes a frame only when the screen
changes, and its H.264 output can carry B-frames with packet timestamps out
of order. ffmpeg filters, ffprobe and browsers then place the same frame up
to a second or more apart, so a cut point picked in one tool lands on the
wrong moment in another. Static stretches are worse: trimming before
resampling drops them, and a 3.4 s hold came out as 1.1 s.

So: put the recording on a constant frame grid first, then pick and cut on
that file only.

```bash
# constant 30 fps grid first, then trim; never trim the raw file
ffmpeg -i raw.mp4 -vf "fps=30,trim=start=12.4:end=17.9,setpts=PTS-STARTPTS" -an seg.mp4
```

Check the result against `ffprobe -show_frames` on the raw file at each beat
you care about. In one take with long gaps and repeated timestamps, ffmpeg's
own frame-rate conversion shifted a beat by 0.85 s; the fix there was a small
script that builds each output frame from the last real frame at or before
its time, using ffprobe's timestamps. If your beats must land on a voiceover,
write that script and keep it in the project.

## Cutting recordings

- **Find cut points by frame index**, on the retimed file. `-ss` before `-i`
  can land on the wrong frame. Use `trim` or `select='between(n,A,B)'`, and
  look at every frame across the boundary.
- **Check both sides of every jump.** Sheets, pickers, crop screens and
  sample pages keep animating for 2 to 8 frames after the tap. Start the next
  segment on the first frame where they are fully gone. Never sign "X is cut
  out" from a hold frame or a contact sheet.
- **Cut forward.** A jump may skip idle time; it may never re-enter a screen
  the viewer has left.
- **Record every range with its reason**: source file hash, from, to, speed,
  what was removed. Recut from that record, never by hand.
- **Excerpts are crops, not retyping.** Crop the exact app pixels and record
  the rectangle and the text. If words beyond the excerpt must go, mask them
  during the transition so the device still shows the app unaltered.
