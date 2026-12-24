# Device chrome

Do not build a phone in CSS. Parameterised device components already exist in
the [HyperFrames registry](https://github.com/heygen-com/hyperframes), and
hand-rolled chassis are where distorted bezels and lost status bars come from.

## The components

| Component | What it does | Variables |
| --- | --- | --- |
| `device-frame-stage` | a phone or tablet as a physical prop; the UI sits in a screen slot, the prop rises, settles and holds | `device` phone or tablet, `cutout` none, island or notch, `body` material |
| `parallax-device-dive` | a phone rises, then the camera pushes through the screen and the app's layers separate | `accent`, `app_title` |
| `ui-focus-zoom` | a full app surface establishes, then the camera zooms and pans to an anchored region and holds | `anchor_x`, `anchor_y` and others |

Add them with the HyperFrames CLI (`npx hyperframes add <name>`) and read each
item's `registry-item.json` for the current variables. They are upstream
code: do not edit a vendored copy, and do not fork one to change a colour.
Brand colour goes in through the variables.

## The two motion rules

**Zoom the chassis, never the screen.** Scale the outer wrapper around the
whole device from its centre. Once the screen layer moves inside the bezel,
the status bar leaves the frame and the cut reads as a crop of a screenshot.

**2D only.** `rotationX`, `rotationY` and `perspective` on a device bow its
straight edges and make the corner radii uneven. It looks like a bad mockup.
Translate and scale.

## Posing `device-frame-stage` for reading

The component's envelope is an entrance, not a reading pose. Measured on one
version while mounting it in a vertical reel (check yours, the numbers can
change):

- **In:** rises from well below its rest position at a slightly reduced
  scale, around an origin near its bottom. At a large host box that dip can
  cross the bottom safe zone. Size the entry pose so it stays inside, and
  assert it in the build.
- **Hold:** an idle float for as long as the clip lasts. Small UI drifting
  under a reader is the "phone just floats" problem.
- **Out:** sinks. Hide the device, or end its clip, before the out phase.

Put deliberate poses on a host wrapper around the whole device clip: uniform
scale and translate, origin at the device centre. An establish pose, a read
pose (as large as the safe zone allows) and, if needed, an away pose for a
change of context. Hold still at the read pose while the viewer reads.

Where a reading hold needs true stillness, set the float amplitude to 0 on the
mounted instance through a build step that asserts the value it replaces
occurs exactly once. Never edit the vendored file.

## Where chrome is forbidden

App Store previews. App Store Connect rejects a preview that frames the
recording, and it counts a scaled-down capture with margins as framing even
with no bezel drawn. See `store-previews.md`.
