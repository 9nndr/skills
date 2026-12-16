# Uploading — App Store previews and Play's YouTube URL

Confidence marks as defined in SKILL.md.

---

# App Store — `fastlane deliver`

```bash
fastlane deliver          # uploads screenshots, previews, and metadata to App Store Connect
```

What is verified: `fastlane deliver` transfers **screenshots** from `fastlane/screenshots` to App
Store Connect `[verified: fastlane docs getting-started/ios/screenshots.md]`.

What is **not** verified: the filename convention and directory placement deliver expects for **app
previews** specifically. `docs.fastlane.tools` was unreachable during recon, so the commonly-cited
pattern — a video file in the same per-locale screenshots directory, prefixed with the device name,
e.g. `fastlane/screenshots/en-US/iPhone 17 Pro Max-01Preview.mp4` — is `[unverified]`.

**Before scripting a preview upload:**

```bash
fastlane deliver --help
fastlane deliver init        # generates a Deliverfile and the metadata tree
```

Read the generated tree and the `--help` output for the current option names
(`app_preview_directory` or similar) rather than trusting a remembered path. Then place one file,
run `fastlane deliver --skip_binary_upload --skip_metadata false` against a test app, and confirm it
lands before wiring the rest.

**Manual upload** is a legitimate fallback: App Store Connect → the version → Previews and
Screenshots → drag the file into the device-size tab. For a three-preview set that is often faster
than debugging the automation, and it is where you must set the poster frame anyway.

## Poster frame

Apple defaults the poster frame to **5 s** `[verified]`. Pick it explicitly in App Store Connect —
the 5 s mark frequently lands on a transition or an empty state.

**Changing the poster frame after approval requires resubmission** `[verified]`. Treat it as part of
the asset, not a cosmetic afterthought.

## Localization

Up to 3 previews per localization `[verified]`. Apple requires screenshots to use a consistent size
across localizations `[verified]`; the equivalent constraint for previews is not stated
`[unverified]`, but matching sizes across locales is the safe default.

---

# Google Play — the YouTube URL

**There is no video file upload.** The Publishing API's `Listing` resource carries a `video` field
documented as *"URL of a promotional YouTube video for the app"*
`[verified: https://www.googleapis.com/discovery/v1/apis/androidpublisher/v3/rest]`.

## Via `supply`

`video` is one of `AVAILABLE_METADATA_FIELDS = %w(title short_description full_description video)`
`[verified: supply/lib/supply.rb]`. Write the URL to:

```
fastlane/metadata/android/<locale>/video.txt
```

`[verified: supply setup.rb path construction]`. One line, the full watch URL, UTF-8 — supply raises
on invalid byte sequences `[verified: uploader.rb]`.

```bash
mkdir -p fastlane/metadata/android/en-US
echo "https://www.youtube.com/watch?v=XXXXXXXXXXX" > fastlane/metadata/android/en-US/video.txt
fastlane supply
```

To upload metadata without touching binaries, use the skip options
`[verified: supply options.rb]`:

```bash
fastlane supply --skip_upload_apk true --skip_upload_aab true
```

## Rules for the video itself

All `[snippet]` — `support.google.com` returned HTTP 403 during recon. Primary source to re-verify:
`https://support.google.com/googleplay/android-developer/answer/9866151`. The Play Console shows a
validation error inline when a URL breaks one of these, which is the quickest check.

- Use a **video** URL — not a playlist, not a channel URL.
- Use the **full** `https://www.youtube.com/watch?v=…` form, **not** a shortened `youtu.be` link.
- The video must be **public** and **not age-restricted**.
- The video must be **embeddable**.
- **Turn monetization off** so no ads play on or before the video.
- Play autoplays roughly the **first 30 seconds**. Front-load the value proposition.
- If autoplay does not happen (device, settings, or connection dependent), Play shows the **feature
  graphic** until the user taps play — so a 1024 × 500 feature graphic is effectively required for
  the video slot to look right.

## Content expectations

Play's listing policies prohibit misleading store assets: a promo video showing features that are
not in the build, or stale UI, is a misleading-metadata rejection `[snippet]`. The video does not
have to be pure screen capture the way an Apple preview does — but what it shows of the app must be
the app you shipped.

---

# Quick comparison

| | App Store | Play |
| :--- | :--- | :--- |
| Deliverable | File upload | YouTube URL |
| Automation path | `fastlane deliver` (preview paths `[unverified]`) | `fastlane supply` via `video.txt` `[verified]` |
| Manual path | App Store Connect → Previews and Screenshots | Play Console → Main store listing → Video |
| Count | Up to 3 per localization `[verified]` | One URL `[verified]` |
| Duration rule | 15–30 s `[verified]` | None from Play; first ~30 s autoplays `[snippet]` |
| Footage rule | App content only, captured on device `[verified]` | Must not misrepresent the app `[snippet]` |
| Poster/fallback | Poster frame, default 5 s, locked after approval `[verified]` | Feature graphic 1024 × 500 `[snippet]` |
