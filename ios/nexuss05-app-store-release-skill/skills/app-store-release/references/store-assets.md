# Store assets: screenshots, previews, icon, header and search art

Everything visual on the product page: what sizes are accepted, what Apple rejects, how to capture and compose, how to validate and upload. Apple updates these specs, so before exporting final files, re-check:
- [Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)
- [App preview specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications)
- [Creative assets specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications)
- [Asset best practices and templates](https://developer.apple.com/app-store/asset-best-practices/)

If those pages disagree with this file, follow Apple and tell the user what changed.

Since October 2026, guideline **2.3.14** covers creative assets explicitly: assets set expectations, they drive the download, and App Review checks that the app matches them. Show the real app with honest data.

## Rules for every image

- **Allowed formats:** PNG or JPEG, RGB, **no alpha channel or transparency**. Transparent PNGs are refused, so flatten them onto a solid background.
- **Exact pixel sizes only.** One pixel off and the upload fails.
- **Every locale** the app lists gets its own localized text, or the text is left off.

## Screenshots

1–10 per device class and language. The first three can appear in search results, so they must explain the app on their own. App Store Connect scales the **largest** set down to smaller classes, never up. If the UI is the same, upload only the largest required size.

| Device class | Accepted sizes (portrait; landscape is swapped) | Notes |
|---|---|---|
| iPhone 6.9" / 6.7" (Dynamic Island, large) | **1320×2868**, 1290×2796, 1260×2736 | the set to ship: covers every smaller iPhone |
| iPhone 6.5" (Face ID, large) | 1284×2778, 1242×2688 | only needed if there is no 6.9" set |
| iPhone 6.3" / 6.1" (Dynamic Island, medium) | 1206×2622, 1179×2556 | scaled if missing |
| iPhone 6.1" / 5.8" (Face ID, medium) | 1170×2532, 1125×2436, 1080×2340 | scaled |
| iPhone 5.5" / 4.7" (Home button) | 1242×2208 / 750×1334 | scaled |
| Foldable iPhone (iPhone Duo) | outer 1398×2034, inner 2007×2853 | **required for every submission from April 2027**; before that, when the app supports it |
| iPad 13" | **2064×2752**, 2048×2732 | **required if the app runs on iPad** (smaller iPads scale from it) |
| Mac, Apple TV, Vision Pro, Apple Watch | see `platforms.md` | each platform has its own set |

## App previews (videos on the product page)

| Rule | Value |
|---|---|
| Length / count | 15–30 s, up to 3 per device class and language; previews show **before** screenshots |
| File | ≤ 500 MB, ≤ 30 fps; H.264 (.mov/.m4v/.mp4, ~10–12 Mbps, High profile ≤ 4.0) or ProRes 422 HQ |
| Audio | stereo AAC 256 kbps or PCM, 44.1/48 kHz; works muted (autoplay is silent) |
| Resolution | iPhone 6.9"–5.8": **886×1920** (landscape 1920×886); iPhone 5.5": 1080×1920; 4.7": 750×1334; iPad: 1200×1600; Mac / Apple TV: 1920×1080; Vision Pro: 3840×2160 |
| Poster frame | defaults to ~5 s; pick it yourself, because it **can't be changed after approval** |
| Content | screen captures of the real app only: no device frames, no hands, no footage that isn't the app. Narration and text overlays are fine |

Recording and export:
```bash
xcrun simctl io booted recordVideo --codec h264 raw.mov        # script the taps so the flow is smooth
ffmpeg -i edit.mov -vf "scale=886:1920:force_original_aspect_ratio=decrease,pad=886:1920:(ow-iw)/2:(oh-ih)/2,fps=30" \
  -c:v libx264 -profile:v high -level 4.0 -b:v 11M -pix_fmt yuv420p -c:a aac -b:a 256k -ar 44100 -ac 2 preview.mp4
```
Processing after upload can take up to a day.

## Product page header and search-results art (2026)

These optional creative assets are shown to people on iOS / iPadOS 27 and later, alongside screenshots, not instead of them. They live in the app's **Asset Library** in ASC.
- For a first release, submit them with the version.
- Once a version is approved, they can be submitted **on their own**, without a new build.

| Placement | Ratio | Image size | Video |
|---|---|---|---|
| Product page header | 21:9 | 3840×1646 (PNG/JPEG) | 3840×1646, 30/60 fps, 5–30 s, loops |
| Search results | 3:2 | 1920×1280 up to 3840×2560 | same sizes, 5–30 s, muted, loops |
| **Universal** (fills either placement) | 16:9 | **5244×2950, PNG only** | — |

Safe areas:
- Apple doesn't publish pixel values: design inside its templates and confirm the crop in ASC's **Preview** tool.
- Good starting points:
  - universal canvas, header crop: centre ~1400×960 px;
  - search canvas: centre ~2170×1030 px.
- Keep the focal point centred, and treat the edges as decoration that may be cropped.

What each asset is for:
- **Header:** a brand moment with one clear idea and little or no text.
- **Search results:** what the app is at a glance (a short line plus 2–3 real screens). For iOS 27 users it replaces your first screenshots in search, so it must sell on its own.

Videos loop, so the last frame must flow into the first.

## In-App Events

| Placement | Ratio | Image | Video |
|---|---|---|---|
| Event card | 16:9 | 1920×1080 – 3840×2160 | 15–30 s, 30/60 fps |
| Event details | 9:16 | 1080×1920 – 2160×3840 | 15–30 s, 30/60 fps |

Use the same style for both. Don't repeat the event badge text ("Live Event", "Major Update"…) in the art.

## App icon

- One **1024×1024** master: square, opaque, no rounded corners (the system masks it).
- With Xcode 26+, build layered **Liquid Glass** icons in **Icon Composer** from one source for iPhone, iPad, Mac and Watch. Check light, dark and tinted appearances and small sizes (Spotlight, Settings).
- No text that becomes unreadable small, no photos, no Apple product images.

## Never put these in any asset

- Prices, discounts, "free", "sale", or anything about price (it varies by country and goes stale).
- URLs, © symbols, "Download now" calls to action.
- Awards, rankings, press quotes, user or download counts, star ratings or testimonials you can't prove.
- Apple's own badges: Editor's Choice, App of the Day, Apple Design Award. The Store shows those itself.
- Other platforms or stores (Android, Google Play…) and competitors' names or logos.
- UI that isn't in the build under review, or paid features shown as free.
- Real people's personal data. Use plausible, clearly sample data.
- Apple device silhouettes in the icon, or Apple product names used as if the app were Apple's.
- Anything unsuitable for a **4+** audience, even if the app is rated higher: gore, sexual content, drugs, self-harm, hate, profanity, weapons pointed at the viewer.

Also: use inclusive imagery, localize every text overlay for each language, and keep it readable at small sizes.

## Capture and compose

1. **Real screens only.**
   - Seed lived-in sample data through a DEBUG-only path, and write down what you used so captures can be reproduced.
   - Jump to screens with deep links or demo flags (`xcrun simctl openurl booted "myapp://route"`) instead of tapping.
2. **Clean status bar** on one simulator (boot only one at a time):
   ```bash
   xcrun simctl status_bar booted override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3
   xcrun simctl io booted screenshot raw/01-home.png
   ```
3. **Write the sequence:**
   - slot 1 is the core promise;
   - slots 2–3 are the two strongest features (still visible in search);
   - slots 4–7 add depth (widgets, Live Activities, personalisation);
   - slots 8–10 build trust (privacy claims only if true, accessibility, offline).

   Headlines are two short lines that add meaning to the image rather than describe it.
4. **Compose with a script**, so a UI or copy change rebuilds everything in seconds. Use Python/Pillow, or HTML rendered by headless Chrome.
   - Use an exact canvas and the app's own palette and art.
   - Frame the real capture (optional for screenshots, never for previews).
   - Localize the captions.
   - Flatten to RGB on save: Pillow `img.convert("RGB").save(...)`.
5. **Study the category first**, i.e. the top apps for your main keyword. Borrow the *style* (rhythm, type scale), never their words or art.

## Validate before upload

Run `templates/check_assets.py` on the output folders. It checks every image's exact size against the accepted list, flags alpha channels, non-RGB colour modes and wrong formats, and enforces PNG for the 5244×2950 universal asset:
```bash
python3 templates/check_assets.py AppStore/screenshots AppStore/creative
```
Then look at a contact sheet and ask:
- Does shot 1 explain the app on its own?
- Is every number real, or obviously sample data?
- Is the text readable at ~300 px wide?
- Is there anything from the "never" list?

## Upload

- **Screenshots and previews:** on the version page (Media Manager) per device class and locale. Name files so they sort in story order (`01-…`, `02-…`). For many locales, use the file-input upload described in `asc-api.md`, or a CLI.
- **Header and search art:**
  1. Product Page Information → Header and Search Results → choose the placement → upload or pick from the Asset Library → Save.
  2. Preview the crops.
  3. Approved assets can be archived; only assets still being prepared can be deleted.
- **CLIs (optional):**
  - fastlane `deliver` uploads screenshots from folders;
  - the community `asc` CLI (`brew install asc`, uses an ASC API key) can upload screenshots, previews and Asset Library images and pull metadata.

  Run `--help` before relying on exact flags.
