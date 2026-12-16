# Store listing asset specs and metadata limits

## Read this before using any number on this page

**Research date: 2026-08-05.**

The authoritative source for everything in this file is Play Console Help article 9866151
("Add preview assets to showcase your app") and its siblings. **Every `support.google.com` and
`play.google.com` URL was CONNECT-blocked during research.** The dimensions, formats, counts,
file-size caps, and character limits below therefore come from search-result snippets or from
training data, not from a primary source.

Confidence marking on every row:

- `[verified]` — read from a primary source this session (the live `androidpublisher:v3`
  discovery document, or `developer.android.com`).
- `[snippet]` — seen only in a search-result summary. Probably right. Confirm before acting.
- `[unverified]` — from training data, no source found. Highest risk of being stale.

**Tell the user this.** When reporting an asset audit, state that the specs could not be verified
and point them at ground truth:

1. **The Play Console upload form itself.** It rejects a wrong-sized asset immediately with the
   expected dimensions in the error. This is the fastest and most reliable check.
2. **Play Console Help** — search "Add preview assets to showcase your app".
3. For anything API-shaped, the discovery document at
   `https://www.googleapis.com/discovery/v1/apis/androidpublisher/v3/rest` is public, needs no
   authentication, and is authoritative.

Do not let an agent assert "your icon must be 512×512" as fact. Say "512×512 per unverified
2026-08-05 research — confirm in the Console".

## Metadata character limits

All fields are **per-locale**.

| Field | Limit | Confidence |
|---|---|---|
| App name / title | 30 characters | `[snippet]` |
| Short description | 80 characters | `[snippet]` |
| Full description | 4000 characters | `[snippet]` |
| Release notes / changelog | 500 characters | `[snippet]` |

The Publishing API `Listing` resource carries exactly `title`, `shortDescription`,
`fullDescription`, `video`, `language`, and **declares no `maxLength` on any of them**
`[verified: discovery document]`. Limits are enforced server-side at commit, so an
over-length string fails at publish time, not at upload time.

Practical consequence: a script cannot validate lengths against the schema. Validate locally:

```bash
# flag over-length metadata across every locale before uploading.
# Counts characters (not bytes) and trims the trailing newline.
check() {  # check <glob> <limit>
  for f in $1; do
    [ -f "$f" ] || continue
    n=$(python3 -c 'import sys;print(len(open(sys.argv[1],encoding="utf-8").read().rstrip("\n")))' "$f")
    [ "$n" -gt "$2" ] && echo "OVER  $f  $n > $2"
  done
  return 0
}

check 'fastlane/metadata/android/*/title.txt'             30
check 'fastlane/metadata/android/*/short_description.txt' 80
check 'fastlane/metadata/android/*/full_description.txt'  4000
check 'fastlane/metadata/android/*/changelogs/*.txt'      500
```

(Those limits are the `[snippet]` values from the table above — adjust if the Console disagrees.)

Count **characters, not bytes** — non-Latin locales blow the byte count long before the
character count.

## Graphics

| Asset | Dimensions | Format | Count | Max file size | Confidence |
|---|---|---|---|---|---|
| App icon | 512 × 512 px, exact | 32-bit PNG, alpha allowed | 1, required | 1024 KB | `[snippet]` |
| Feature graphic | 1024 × 500 px, exact, landscape | JPEG or 24-bit PNG, **no alpha** | 1, required | 15 MB is the API transport cap `[verified]`; the Console limit is lower | dims/format `[snippet]`, cap `[verified]` |
| Phone screenshot | each side 320–3840 px; longer side ≤ 2× shorter side (between 16:9 and 9:16); 1080 px+ recommended, e.g. 1080 × 1920 | JPEG or 24-bit PNG, no alpha | min 2, max 8 | 8 MB each | `[snippet]` |
| 7-inch tablet screenshot | same 320–3840 px and ratio rules; typical 1200 × 1920 (P) or 1920 × 1200 (L) | JPEG or 24-bit PNG, no alpha | up to 8; **min 4** for large-screen eligibility | 8 MB | `[snippet]` |
| 10-inch tablet + Chromebook screenshot | same rules; typical 1600 × 2560 (P) or 2560 × 1600 (L) | JPEG or 24-bit PNG, no alpha | up to 8; **min 4** | 8 MB | `[snippet]` |
| Wear OS screenshot | 384 × 384 px, 1:1 | JPEG or 24-bit PNG, no alpha | min 1 | 8 MB | `[snippet]` |
| Android TV screenshot | 16:9 landscape, 1280 × 720 or 1920 × 1080 | JPEG or 24-bit PNG, no alpha | min 1 | 8 MB | `[unverified]` |
| Android TV banner (store listing) | 1280 × 720 px | JPEG or 24-bit PNG | 1, required for TV | — | `[unverified]` |

### The two TV banners are different things

- **In-app home-screen banner**: **320 × 180 px** drawable in `res/drawable-xhdpi/`, declared with
  `android:banner` in the manifest. A resource requirement, not a store asset.
  `[verified: developer.android.com/training/tv/publishing/checklist]`
- **Store listing TV banner**: a separate 1280 × 720 upload in Play Console.
  `[unverified]`

Confusing them is common and the manifest one is the verified number.

### Large-screen screenshots

The "at least 4 tablet/Chromebook screenshots" figure is `[snippet]` and is the **most likely row
on this page to be wrong** — specifically, whether it is a hard publishing requirement or a
condition for tablet-optimised ranking and badging. The wording matters. Verify it in the Console
before telling a user their submission is blocked on it.

### Wear OS clipping

Most Wear devices are round, so the corners of the 384 × 384 image are clipped. Keep critical UI
in a centred safe zone. `[snippet]`

Content rules for Wear screenshots `[snippet]`: no device frames, no added background, text, or
graphics that are not in the app, no transparency.

## `imageType` values the Publishing API accepts

Verbatim from the `edits.images.upload` path-parameter enum
`[verified: discovery document]`:

```
appImageTypeUnspecified
phoneScreenshots
sevenInchScreenshots
tenInchScreenshots
tvScreenshots
wearScreenshots
icon
featureGraphic
tvBanner
```

**There is no image type for Android Auto or Android XR.** Auto apps reuse the phone listing plus
a Console-side Auto declaration `[unverified]`. Any tooling claiming to upload "Auto
screenshots" via the API is wrong. This one is a verified negative — the enum is complete.

`edits.images.upload` accepts `image/*` with a transport `maxSize` of 15 728 640 bytes (15 MiB)
`[verified]`. That is the API ceiling, not the Console's per-asset limit, which is lower.

## Where the files live for `fastlane supply`

Verified from fastlane's `supply/lib/supply.rb` and `setup.rb`:

```
fastlane/metadata/android/en-US/images/
├── icon.png                 # single file
├── featureGraphic.png       # single file
├── tvBanner.png             # single file
├── phoneScreenshots/        # directory, globbed *.{png,jpg,jpeg}, lexicographic order
├── sevenInchScreenshots/
├── tenInchScreenshots/
├── tvScreenshots/
└── wearScreenshots/
```

Screenshot ordering is **lexicographic by filename**, so use zero-padded numeric prefixes
(`01_`, `02_`, …). With plain `1_`…`10_`, `10_` sorts before `2_` and the listing order silently
scrambles.

## Local validation

Check dimensions and alpha before uploading — the specs may be uncertain, but the *shape* of the
check is not:

```bash
# ImageMagick: dimensions, format, and alpha channel for every listing image
find fastlane/metadata/android -path '*/images/*' \( -name '*.png' -o -name '*.jpg' \) \
  -exec identify -format '%f  %wx%h  %m  alpha=%A\n' {} \;
```

Rules that hold regardless of the exact numbers:

- The icon is the only asset where alpha is allowed. Everything else must be opaque — a
  transparent feature graphic or screenshot is rejected.
- Exact-dimension assets (icon, feature graphic) are exact. There is no tolerance.
- Screenshots are range-and-ratio constrained, not fixed size.
- Strip EXIF and colour profiles; oddly-profiled PNGs occasionally fail the upload.

Strip alpha from a feature graphic:

```bash
convert featureGraphic.png -background white -alpha remove -alpha off featureGraphic-flat.png
```
