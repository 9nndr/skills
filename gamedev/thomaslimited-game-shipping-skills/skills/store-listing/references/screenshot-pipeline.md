# Automated screenshot pipeline

Manual screenshots rot. The UI changes, the captions stay, and six months later your store page
shows a build nobody can install. Generating them from the game in a headless run fixes that and
takes about half a day.

This is the approach used on a shipped Godot game; the structure transfers to any engine that can
render offscreen and any app that can be driven by a UI test.

## The shape

```
tools/capture_store_assets.gd        # a headless scene, run from CI or a make target
   SHOTS       = [{screen, params, caption_key}, …]
   DEVICE_SIZES= {phone: 1920×1080, tablet7: 1920×1080, tablet10: 2560×1440}
   FEATURE     = 1024×500

   for each device size:
       resize the root viewport
       for each shot:
           pass 1: navigate to the screen, seed deterministic state, render → game frame
           pass 2: draw a branded canvas, place the frame inside it, draw the caption
           save PNG to export/store/<device>-<n>-<slug>.png
   render the feature graphic separately
   write a .gdignore into the output dir so the engine never imports the PNGs back
```

Two passes matter. A single pass that draws the caption over the live game covers the HUD and
looks like a mistake; the second pass composes the captured frame into a margin-bearing canvas
where the caption has its own space.

## Deterministic state

The most common failure is a screenshot showing an empty inventory or zero score because the
capture ran on a fresh save. Seed explicitly:

```gdscript
var p := Profile.create("Mai", "fox", 3)
p.resources = {"wood": 500, "stone": 500, "gold": 500}
p.stars = 42
p.tutorials_seen = ALL_TUTORIALS      # no first-run popups in the shot
```

Also: fixed RNG seed, animations either disabled or advanced to a chosen frame, and any
"new!" badges cleared.

## Sizes to emit

| Target | Size | Notes |
|---|---|---|
| Play phone (landscape) | 1920 × 1080 | ≥4 at this size for promo eligibility |
| Play 7" tablet | 1920 × 1080 | same aspect is fine |
| Play 10" tablet | 2560 × 1440 | |
| Play feature graphic | 1024 × 500 | text well inside the edges |
| Play icon | 512 × 512 | 32-bit PNG with alpha |
| App Store iPhone 6.9" | 2868 × 1320 landscape / 1320 × 2868 portrait | everything smaller scales from this |
| App Store iPad 13" | 2752 × 2064 landscape / 2064 × 2752 portrait | required if iPad-compatible |
| App Store icon | 1024 × 1024 | **no alpha** — strip it in the export step |

Emit a portrait and a landscape set only if the app actually supports both orientations.

## Caption rendering

- lay the caption out with a wrapped label whose width is capped (e.g. 58% of the canvas) so long
  translations wrap instead of clipping — the single most common bug in this pipeline
- render captions from the **same i18n table the game uses**, so a localized screenshot set is a
  loop over locales rather than a second design job
- check the longest translation, not the English, when choosing the font size

## Keep the output out of the build

Generated PNGs sitting in the project get imported by the engine and shipped inside the app,
adding tens of megabytes to a download for files no player will ever see.

- write a `.gdignore` (Godot) / equivalent ignore marker into the output directory
- add the directory to the export/packaging exclude filter
- delete any `.import` sidecars that were created before you added the ignore

Verify by checking the built package size before and after.

## Other engines

| Engine / stack | Mechanism |
|---|---|
| Unity | a test-runner scene with `ScreenCapture.CaptureScreenshot` at forced resolutions |
| Flutter | integration tests + `flutter screenshot`, or fastlane's Flutter plugin |
| React Native | Detox + fastlane `snapshot` |
| Native iOS | XCUITest + fastlane `snapshot`, which also handles every device size and locale |
| Native Android | Espresso + fastlane `screengrab` |

fastlane's `snapshot`/`screengrab` plus `frameit` is the shortest path for native apps: it drives
the simulator/emulator per device size and locale and can frame and caption the output. For a
game engine, the in-engine capture above is usually less work than driving a UI test framework.

## Uploading

Both stores accept these via API, so the same CI job that captures can upload:

- Play: `fastlane supply` or the Android Publisher API (listing images are per language)
- Apple: `fastlane deliver` or App Store Connect API

See the `store-release` skill for credentials and pipeline setup.
