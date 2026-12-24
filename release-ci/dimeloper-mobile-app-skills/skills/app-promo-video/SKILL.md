---
name: app-promo-video
description: Build promo video for a mobile app (vertical reels for Reels, TikTok and Shorts, App Store app previews, a Google Play preview on YouTube, landing-page hero loops and UGC-style ads) from real captures, composed in HyperFrames, and pass a fail-closed QA gate on the encoded mp4 before anyone calls it ready. Covers picking a delivery format and its safe zones, full-device captures, retiming simulator recordings, registry device chrome, App Store preview rules (full-bleed, no frame, silent audio track), cover frames and AI UGC b-roll. Use for app marketing video, reels, app previews, store video, product demo clips, a /brag cut, or when a cut looks fine in preview and wrong as an ad or gets rejected by App Review.
license: MIT
---

# App promo video

Make a cut that survives the platform it ships on. Composing is the easy part.
Almost every defect this skill was written from came from one of three places:
the wrong asset went into the device, the copy and the cut fought each other,
or nobody looked at the encoded file.

```
brief + storyboard -> capture -> compose -> render -> QA gate -> creative review -> delivery
                        real app               mp4     encoded     full playback     destination
```

Prerequisites: [HyperFrames](https://github.com/heygen-com/hyperframes)
(HTML rendered to video, with a registry of device components) and ffmpeg.
[/brag](https://github.com/latent-spaces/brag) is optional: it turns a project
into a launch video with HyperFrames, and its output goes through the same QA
gate. Captures come from `store-capture`, or any full-device simulator,
emulator or device recording.

## Invariants

**One table of numbers.** Canvas sizes, safe zones, device capture sizes and
file-size budgets live in one config file in the video project
(`formats.json`, say), never restated in a composition or a script. A
measurement then fixes every cut at once. Mark each safe zone measured or
provisional; treat a near-miss against a provisional one as a fail.

**`hyperframes check` is necessary and not enough.** It reads the
composition. It cannot see what the encoder produced. The QA gate runs on the
mp4.

**A frame you did not look at cannot pass.** Extract frames, read every one,
and write down what you saw. No script signs a review.

**Device chrome comes from the HyperFrames registry.** Do not hand-roll a CSS
phone; hand-rolled ones are where distorted bezels and lost status bars come
from (`references/device-chrome.md`).

**Real app, real data.** Every screen is a capture of the shipped app with
demo data. Never draw, generate or retouch UI.

## Build order

### 0. Decide what the piece has to do

Pick one role before any concept: a launch introduction, a feature
demonstration, a use-case story or an update announcement. A new account or a
product with no published introduction needs the introduction first; an
unpublished video has taught the audience nothing. Role is not format: an
introduction can be a reel or a carousel.

Then: one audience, one promise, one next action. Every piece has to make
sense to a viewer who has seen nothing else.

### 1. Check the feature exists, then write the script

Before ranking concepts, check that each feature you plan to show is
reachable in the current build: the UI action, who is eligible, any quota,
and what the user actually gets. An endpoint or an old component is not proof
of a live feature. If the payoff is unreachable, change the story, not the
app.

Write the script before the storyboard: openings tried, then per beat what
the viewer should understand, the overlay copy, the evidence on screen, the
claim limits, and what the transition means. Review it at feed size; a dense
phone paragraph needs an enlarged detail or a short excerpt outside the
device.

### 2. Pick the format, then capture for it

`references/formats.md` has the table: App Store preview (886 x 1920 on
current iPhones, no device frame), social vertical, square, YouTube (also the
Google Play preview), landing loop. Pick before capturing; an App Store
preview and a reel need different footage.

Capture full-device masters (`references/capture.md`):

- Stills at a device's exact native size, status bar included. A cropped card
  in a device frame is a black, empty bezel.
- Seed demo data with a frozen reference date, relaunch after seeding, sign
  in off camera.
- **Retime every simulator recording onto a constant frame rate before
  choosing a single cut point.** simctl writes frames only when the screen
  changes, and different tools place the same frame up to seconds apart on
  the raw file.

### 3. Plan the edit, then prove the motion on a window

Write a per-beat motion plan before animating:

| Beat | Viewer understands | Source range and screen state in/out | Device pose | Copy in/out | Transition purpose | Reading hold |
| --- | --- | --- | --- | --- | --- | --- |

Cut forward through the flow: never re-enter a screen the viewer has left.
Spend screen time on the readable proof, not on navigation, pickers or crops.
Build the whole cut from one schedule, and before the full render, render a
short window of the payoff at final quality and check every boundary in it.

### 4. Render, then run the QA gate

Render the mp4, then run the gate in `references/qa.md` on the encoded file:
duration, size and frame rate checked, frames extracted at every cut, beat,
hold and both sides of every jump, every frame read and scored against the
fail list. Any blocker means fix, re-render, re-run. For an App Store preview
also run the checks in `references/store-previews.md`.

### 5. Finish, then ask for sign-off

When the encoded cut tells the story, keep that export as the baseline and do
one finishing pass on your own initiative: a short, measured polish list
split into defects and preferences; the copy read as one sequence for accuracy
and claims; reading holds and the call to action checked; implementation
language taken off screen. Render one comparison candidate. Stop when what is
left is preference.

Sound comes last. Each spoken line sits over the beat whose evidence it
names; a music bed ducks under the voice; one or two effects that match
something on screen; loudness normalised for the destination (about -14 LUFS
for social). Then watch it in full, once with sound and once muted, at phone
size. A sampled frame does not prove pacing.

### 6. Deliver

Technical, creative and delivery approval are separate. Delivery means the
final file on a real phone and in the destination's own preview (the
Instagram composer, App Store Connect's preview), the cover frame chosen on
purpose, platform AI labels on where they apply, music rights confirmed.
Never publish from this skill; scheduling a draft is the furthest it goes.

## Bugs already found: do not reintroduce

Each is a checkable assertion, not a style note.

1. **Stills must be full-device.** A cropped card plus `object-fit: contain`
   is a black bezel. Composite the chrome onto the card, or recapture.
2. **Hard-cut screens.** Never crossfade two stills. Hide the outgoing and
   show the incoming at the same timestamp, within one frame.
3. **Copy leaves before the UI cuts.** Fade the outgoing headline about 0.3 s
   before the next scene starts. An empty-copy beat is required; two headlines
   on screen at once is a fail.
4. **Zoom the chassis, not the screenshot.** Scale the whole device wrapper
   from its centre. Panning the screen inside the bezel hides the status bar.
5. **No 3D on a device.** `rotationX`, `rotationY` and `perspective` warp the
   chassis. 2D translate and scale only.
6. **No stray focus rings.** A debug artifact that reads as a UI bug.
7. **Copy never sits on the UI.** It lives in the overlay, inside the safe
   zone.
8. **A timed `<video>` cannot nest inside a timed `<section>`** in
   HyperFrames. Wrap it in an untimed element.
9. **Every edit point must be visible to the gate.** A timeline-driven overlay
   with the screens inside a sub-composition once gave the gate 5 frames for a
   33 s cut. Derive sample times from the same schedule the timeline uses, and
   fail when any stretch goes unsampled for more than a second or two.
10. **Check both sides of every jump cut.** A sheet dismissing, a picker or a
    crop screen sliding away lasts 2 to 8 frames after the tap. Find cut
    points by frame index and start the next segment on the first frame where
    the removed state is fully gone.
11. **Hold the device still while UI must be read.** The registry stage's
    idle float is an entrance behaviour, not a reading pose.
12. **Enlarge a detail from where it lives.** Mark the region on the device,
    then lift the same pixels out. Never swap the device for an unrelated card
    on one frame.
13. **Show processing honestly.** When a result arrives later, give the wait
    its own beat; never cut a request straight to its output.
14. **An App Store preview is the recording, edge to edge.** No bezel, no
    caption band, no side margins, no rounded mask, no icon end card. Apple
    rejects any layout that shrinks the capture inside the frame
    (`references/store-previews.md`).

## References

| File | When |
| --- | --- |
| `references/formats.md` | choosing a format; measuring a safe zone |
| `references/capture.md` | full-device stills, retiming recordings, cutting clips |
| `references/device-chrome.md` | the registry device components and how to pose them |
| `references/qa.md` | the fail-closed gate on the encoded mp4, and what each approval proves |
| `references/store-previews.md` | App Store previews, the Play preview, cover frames, store creative assets |
| `references/ugc-cutaway.md` | person-holding-phone ads, and why the screen is never generated |
| `references/ai-ugc-lifestyle.md` | an AI UGC ad as b-roll and voiceover with real app inserts |
