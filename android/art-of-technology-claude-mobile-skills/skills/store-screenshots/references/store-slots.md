# Store screenshot slots — dimensions, counts, formats

Confidence marks: `[verified]` = read off the vendor's own page on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

---

## App Store

Source: Apple's screenshot specification page on developer.apple.com, fetched **2026-08-05**
(`https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/`).
Re-check it before a release — Apple adds and retires display classes with new hardware.

Rules `[verified]`:

- **1 to 10 screenshots** per localization.
- `.jpeg` / `.jpg` / `.png`.
- **No alpha channels or transparencies.**
- Use the same screenshot size consistently across all localizations.

| Display size | Status | Portrait px | Landscape px |
| :--- | :--- | :--- | :--- |
| **iPhone 6.9"** | **REQUIRED** if the app runs on iPhone | **1260 × 2736** (primary) or **1320 × 2868** (alt) | 2736 × 1260 / 2868 × 1320 |
| iPhone 6.5" | REQUIRED only if 6.9" is not provided | 1284 × 2778; alt 1242 × 2688 | 2778 × 1284 / 2688 × 1242 |
| iPhone 6.3" | Optional | 1179 × 2556; alt 1206 × 2622 | mirrored |
| iPhone 6.1" | Optional | 1170 × 2532; alts 1125 × 2436, 1080 × 2340 | mirrored |
| iPhone 5.5" | Optional | 1242 × 2208 | 2208 × 1242 |
| iPhone 4.7" | Optional | 750 × 1334 | 1334 × 750 |
| **iPad 13"** | **REQUIRED** if the app runs on iPad | **2064 × 2752** (primary) or **2048 × 2732** (alt) | 2752 × 2064 / 2732 × 2048 |
| iPad 12.9" | Optional | 2048 × 2732 | 2732 × 2048 |
| iPad 11" | Optional | 1488 × 2266; alts 1668 × 2420, 1668 × 2388, 1640 × 2360 | mirrored |
| iPad 10.5" | Optional | 1668 × 2224 | 2224 × 1668 |
| iPad 9.7" | Optional | 1536 × 2048 (with status bar) | 2048 × 1536 |
| Mac | REQUIRED for Mac apps | 16:10 — 1280 × 800, 1440 × 900, 2560 × 1600, 2880 × 1800 | |
| Apple TV | REQUIRED for tvOS | 1920 × 1080, 3840 × 2160 | |
| Vision Pro | REQUIRED for visionOS | 3840 × 2160 | |
| Apple Watch | REQUIRED for watchOS | Ultra 3 422 × 514; Ultra 2 / Ultra 410 × 502; S11 / S10 416 × 496; S9 / S8 / S7 396 × 484; S6 / S5 / S4 / SE3 / SE 368 × 448; S3 312 × 390 | |

The REQUIRED/optional labelling above is `[verified]`. The claim that App Store Connect
**auto-scales** the 6.9" and 13" sets down to the smaller classes — the reason you only need two
iPhone/iPad sets — is `[snippet]`. If Connect complains about a missing smaller class, capture it
natively rather than scaling.

---

## Google Play

Every Play number below is `[snippet]`: `support.google.com` returned HTTP 403 at the proxy during
recon, so none of it was read off Google's own page. Primary source to re-verify:
`https://support.google.com/googleplay/android-developer/answer/9866151`. The Play Console upload
dialog states the live limits and is the fastest cross-check.

| Asset | Dimensions | Format | Count | Max size |
| :--- | :--- | :--- | :--- | :--- |
| App icon | 512 × 512 exact | 32-bit PNG, **alpha allowed** | 1, required | 1024 KB |
| Feature graphic | 1024 × 500 exact, landscape | JPEG or 24-bit PNG, **no alpha** | 1, required | 15 MB (API cap `[verified]`) |
| Phone screenshot | each side 320–3840 px; longer side ≤ 2 × shorter side; 1080 px+ recommended | JPEG or 24-bit PNG, no alpha | min 2, max 8 | 8 MB each |
| 7" tablet screenshot | same rules; typical 1200 × 1920 (P) / 1920 × 1200 (L) | JPEG or 24-bit PNG, no alpha | up to 8; **min 4** for large-screen eligibility | 8 MB |
| 10" tablet + Chromebook | same rules; typical 1600 × 2560 (P) / 2560 × 1600 (L) | JPEG or 24-bit PNG, no alpha | up to 8; **min 4** | 8 MB |
| Wear OS screenshot | 384 × 384, 1:1 | JPEG or 24-bit PNG, no alpha | min 1 | 8 MB |
| Android TV screenshot | 16:9, 1280 × 720 or 1920 × 1080 | JPEG or 24-bit PNG, no alpha | min 1 | 8 MB |
| Android TV banner (store) | 1280 × 720 `[unverified]` | JPEG or 24-bit PNG | 1, required for TV | — |

The **"longer side ≤ 2 × shorter side"** constraint is the one that bites: a 1080 × 2400 phone
capture has a ratio of 2.22, which **exceeds 2:1** and can be rejected. Either capture on a 16:9
profile (1080 × 1920) or pad to a compliant box — see `ffmpeg-images.md`.

Image types the Publishing API accepts, verbatim from the discovery document
`[verified: https://www.googleapis.com/discovery/v1/apis/androidpublisher/v3/rest]`:

```
appImageTypeUnspecified  phoneScreenshots  sevenInchScreenshots  tenInchScreenshots
tvScreenshots  wearScreenshots  icon  featureGraphic  tvBanner
```

There is **no image type for Android Auto or Android XR** `[verified]`. Anything claiming to upload
"Auto screenshots" programmatically is wrong.

Content rules `[snippet]`: no device frames on Wear screenshots; no added background, text, or
graphics that are not present in the app for Wear; no transparency anywhere. Most Wear devices are
round, so keep critical UI inside a centred safe zone of the 384 × 384 image.

---

## Device frames (`fastlane frameit`)

`fastlane frameit` puts screenshots inside device bezels with titles and backgrounds. **Nothing
about frameit was verifiable during recon** — `docs.fastlane.tools` was blocked and the in-repo
README is a redirect stub. Treat every frameit command, flag, and `Framefile.json` key as
`[unverified]` and check `fastlane frameit --help` before using it.

Two things hold regardless of the tool's details:

- Framing changes the pixel dimensions, so frameit must run **before** any final resize-to-spec step.
- The framed output must still satisfy the store's dimension and alpha rules — re-measure after
  framing, never assume.
