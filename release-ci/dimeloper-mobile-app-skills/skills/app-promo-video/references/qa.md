# The QA gate on the encoded mp4

Fail closed. A cut is not ready until every frame below has been looked at
and every blocker is gone. This applies to any app promo video: a HyperFrames
cut, `/brag` output, a reel, an App Store preview, a landing loop.

`hyperframes check` passing is **not** visual QA. Encode the mp4, then
inspect the pixels of the encoded file.

## 1. Check the file

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,codec_name,profile,level:format=duration,size,bit_rate \
  -of default=nw=1 cut.mp4
```

Fail on: a resolution that is not the format's canvas, a duration that does
not match the composition's, a frame rate above the format's maximum, or a
file over the destination's budget.

## 2. Extract the frames

From the mp4, never from composition snapshots. Derive the times from the
same schedule that drives the timeline, not from a list typed by hand:

- every scene and clip start and end, including clips inside mounted
  sub-compositions (at their mount offset);
- the frame either side of each of those;
- every frame across each jump cut inside a clip, by frame index;
- the middle of every hold;
- the first and last frame.

Then fail if any stretch longer than about 1.5 s has no sampled frame.

```bash
# one exact frame at a time (seek after -i, so the decode is accurate)
ffmpeg -v error -i cut.mp4 -ss 12.367 -frames:v 1 _qa/f_12.367.png
# every frame across a jump, by index
ffmpeg -v error -i cut.mp4 -vf "select='between(n,368,376)'" -fps_mode passthrough _qa/jump_%03d.png
# one frame per second as a contact sheet, for the overall read
ffmpeg -v error -i cut.mp4 -vf "fps=1,scale=270:-2,tile=8x4:padding=6:color=white" -frames:v 1 _qa/sheet.png
```

Write the frame list and a checklist next to the frames. The checklist starts
unsigned.

## 3. Read every frame

Open every extracted frame. A frame you did not look at cannot pass. With many
frames, sub-agents can describe them in batches, but open the cut frames
yourself.

## 4. Score against the fail list

Any blocker: not ready. Fix, re-render, run the gate again. Review holds and
transitions; a defect that is visible for a few frames is a finding even when
the hold either side is clean.

| ID | Fail if |
| --- | --- |
| `screen-fill` | The phone screen shows an empty black or letterbox region; the UI does not fill the bezel. `object-fit: contain` on a still that is not the device's aspect is this bug. |
| `status-bar` | A zoom or punch-in hid the Dynamic Island or 9:41. Zoom the whole device, never pan the screenshot inside the bezel. |
| `stacked-copy` | Two headlines or eyebrows visible at once. The outgoing copy finishes fading before the screen cuts; the incoming copy starts after. |
| `ghost-ui` | Two app screens dissolving through each other. Hard-cut stills within one frame. |
| `copy-over-ui` | A headline or label overlapping the phone UI. Copy lives in the overlay. |
| `safe-zone` | Key content inside the format's keep-out zone. Read the zone from the config; measure rendered pixels, because outlines, shadows and entrance motion reach past layout boxes. |
| `bezel-distort` | 3D rotation or perspective warping the chassis. |
| `focus-ring` | A stray focus ring around UI. |
| `wrong-asset` | A cropped card or marketing crop used as a phone screen (no status bar, wrong aspect). |
| `unintended-ui` | An excluded state appears for even one frame: a system sheet, picker, crop screen, sample page, or a screen the storyboard cut. It hides on either side of a jump, so check both. |
| `framed-preview` | App Store preview only: any device frame, caption band, side margin, rounded mask or end card; the recording does not touch all four edges in every sampled second. |

A short **empty-copy beat** (headline out, UI cuts, headline in) is required,
not a fail. Ghosted UI during that beat is a fail.

## Habits that catch what the list misses

- **Measure margins; do not eyeball them.** Prove any detector you write by
  making it fire on a planted violation first.
- **Look for missing motion as well as extra motion.** A frame-difference
  scan finds one-frame flashes and frozen stretches; map each to a planned
  event or fix it.
- **Check demo consistency.** Dates, currencies and before and after states
  have to agree across shots.
- **Re-renders are not byte-identical.** A review carries over only to frames
  that hash the same; re-open the rest.
- **Draft labels stay** until the owner asks to publish. Removing one changes
  the file and needs a new render and gate.
- **Never declare ready from one hero frame.** If you extracted a bad frame
  in this session and shipped anyway, say so; do not call it a known
  trade-off.

## What each approval proves

| Stage | Evidence | Does not prove |
| --- | --- | --- |
| Plan | Brief and storyboard reviewed at feed size | Pacing or encoding |
| Composition check | `hyperframes check`: lint, runtime, layout | Encoded pixels, story |
| Encoded technical review | This gate: file checks, every sampled frame read, no blocker | Continuous playback, audio, destination fit |
| Creative review | Full playback with sound and muted, legibility, visible proof, call to action | Real phone, destination |
| Delivery review | The final file on a real phone and in the destination's preview | Audience response |

If nobody has watched the cut at normal speed, mark pacing and muted
comprehension "pending", not "pass".
