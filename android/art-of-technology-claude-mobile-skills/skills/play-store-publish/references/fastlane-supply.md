# fastlane supply

`supply` is the fastlane action for the Play Publishing API. The Fastfile action name is
`upload_to_play_store`; the standalone CLI is `fastlane supply`.

Everything about constants, the directory tree, the option list, and upload ordering below is
read from fastlane's own source (`supply/lib/supply.rb`, `setup.rb`, `uploader.rb`,
`options.rb`) as of 2026-08-05. The bare CLI verbs (`init`, `run`) and `track_promote_to` are
`[unverified]` — the docs host was unreachable; they are long-standing but confirm against
`fastlane supply --help` if a command is rejected.

## Bootstrap

```bash
# install
gem install fastlane
# or, in a Gemfile-managed repo
bundle exec fastlane --version

# scaffold, then pull the existing listing down from Play into metadata/android/
fastlane supply init --json_key fastlane/play-store-key.json --package_name com.example.app

# upload
fastlane supply run
```

`supply init` writes the on-disk tree from whatever is already live on Play. Run it once against
a real app rather than hand-creating the directories — it gets the locale directory names right,
which is the part that most often goes wrong.

## Appfile

`fastlane/Appfile`:

```ruby
json_key_file("fastlane/play-store-key.json")   # or set SUPPLY_JSON_KEY_DATA in CI
package_name("com.example.app")
```

## The metadata tree

Root is `fastlane/metadata/android/` when fastlane is in use, otherwise `metadata/`. Structure
derived from `setup.rb` path construction plus the constants in `supply.rb`:

```
fastlane/
├── Appfile
├── Fastfile
└── metadata/
    └── android/
        ├── en-US/
        │   ├── title.txt                  # app title
        │   ├── short_description.txt
        │   ├── full_description.txt
        │   ├── video.txt                  # full YouTube watch URL, not an upload
        │   ├── changelogs/
        │   │   ├── default.txt            # fallback when <versionCode>.txt is absent
        │   │   ├── 142.txt                # <versionCode>.txt — release notes for code 142
        │   │   └── 143.txt
        │   └── images/
        │       ├── icon.png               # 512x512
        │       ├── featureGraphic.png     # 1024x500
        │       ├── tvBanner.png
        │       ├── phoneScreenshots/
        │       │   ├── 1_en-US.png
        │       │   ├── 2_en-US.png
        │       │   └── ...
        │       ├── sevenInchScreenshots/
        │       ├── tenInchScreenshots/
        │       ├── tvScreenshots/
        │       └── wearScreenshots/
        └── de-DE/
            └── ... (same shape)
```

Verbatim constants from `supply/lib/supply.rb`:

```ruby
AVAILABLE_METADATA_FIELDS = %w(title short_description full_description video)
IMAGES_TYPES              = %w(featureGraphic icon tvBanner)
SCREENSHOT_TYPES          = %w(phoneScreenshots sevenInchScreenshots tenInchScreenshots
                               tvScreenshots wearScreenshots)
IMAGES_FOLDER_NAME        = "images"
CHANGELOGS_FOLDER_NAME    = "changelogs"
IMAGE_FILE_EXTENSIONS     = "{png,jpg,jpeg}"
```

Rules that follow from the source:

- **Text fields.** Only those four metadata fields exist. Anything else in the locale directory
  is ignored. All files must be valid **UTF-8** — invalid byte sequences raise.
- **Changelog resolution.** `changelogs/{versionCode}.txt` → else `changelogs/default.txt` →
  else skip with a message. A missing changelog is not an error, so a typo'd version code
  silently ships an empty What's New.
- **Screenshots.** `supply init` writes `images/{screenshot_type}/{n}_{language}.{ext}`. On
  upload, `supply` globs `images/{screenshot_type}/*.{png,jpg,jpeg}` — any filename works, but
  ordering is **lexicographic**, so the numeric prefix is what controls display order. Use
  zero-padded prefixes (`01_`, `02_`, …) once you pass nine screenshots, or `10_` sorts before
  `2_`.
- **Non-screenshot images** are `images/{image_type}.{ext}` — a single file, not a directory.
- **Locale directory names.** `Supply::Languages::ALL_LANGUAGES` holds 81 entries in underscore
  form (`en_US`, `pt_BR`, `es_419`), but the API returns and `setup.rb` writes BCP-47 hyphen
  form (`en-US`, `de-AT`). Let `supply init` create the directories rather than guessing; if you
  must create one by hand, copy the casing of an existing one.

## Upload ordering

`uploader.rb` runs, in this order:

1. `upload_apks()` / `upload_bundles()` — APKs and AABs are **mutually exclusive**; supply aborts
   if both are given.
2. Mapping files, per version code.
3. Track update — **only if new binaries were uploaded**.
4. Per language, in a `QueueWorker`: `upload_metadata()`, `upload_images()`,
   `upload_screenshots()`, `upload_changelog()`.

Guardrails enforced by `uploader.rb`:

- Draft releases cannot carry a rollout percentage.
- `rollout` is **required** when `release_status: "inProgress"`.
- Multiple releases in a track require an explicit `version_code`.
- At most one main and one patch OBB per APK (legacy APK path only).

## Options

| Option | Env var | Default |
|---|---|---|
| `json_key` | `SUPPLY_JSON_KEY` | from Appfile |
| `json_key_data` | `SUPPLY_JSON_KEY_DATA` | from Appfile |
| `package_name` | `SUPPLY_PACKAGE_NAME` | from Appfile |
| `track` | `SUPPLY_TRACK` | `production` |
| `release_status` | `SUPPLY_RELEASE_STATUS` | `completed` |
| `rollout` | — | none; string fraction `0`–`1`, e.g. `"0.1"` |
| `aab` | `SUPPLY_AAB` | searches build outputs |
| `apk` | `SUPPLY_APK` | searches build outputs |
| `metadata_path` | `SUPPLY_METADATA_PATH` | searches `fastlane/metadata` |
| `version_code` | `SUPPLY_VERSION_CODE` | from Appfile |
| `changes_not_sent_for_review` | `SUPPLY_CHANGES_NOT_SENT_FOR_REVIEW` | `false` |
| `skip_upload_apk` / `_aab` / `_metadata` / `_changelogs` / `_images` / `_screenshots` | `SUPPLY_SKIP_UPLOAD_*` | `false` |
| `mapping` | `SUPPLY_MAPPING` | none |
| `in_app_update_priority` | `SUPPLY_IN_APP_UPDATE_PRIORITY` | none (0–5) |
| `validate_only` | `SUPPLY_VALIDATE_ONLY` | `false` |

`release_status` accepts exactly `completed`, `draft`, `halted`, `inProgress`
(`Supply::ReleaseStatus`).

Note the default `track` is `production`. A bare `fastlane supply run` with no arguments pushes
to production. Always pass `track:` explicitly.

## Complete Fastfile

`fastlane/Fastfile`:

```ruby
default_platform(:android)

platform :android do
  desc "Build a signed release AAB"
  lane :build do
    gradle(task: "clean")
    gradle(
      task: "bundle",
      build_type: "Release",
      properties: {
        "android.injected.signing.store.file"     => ENV.fetch("UPLOAD_KEYSTORE_PATH"),
        "android.injected.signing.store.password" => ENV.fetch("UPLOAD_KEYSTORE_PASSWORD"),
        "android.injected.signing.key.alias"      => ENV.fetch("UPLOAD_KEY_ALIAS"),
        "android.injected.signing.key.password"   => ENV.fetch("UPLOAD_KEY_PASSWORD")
      }
    )
  end

  desc "Dry run — validate the edit without committing it"
  lane :validate do
    build
    upload_to_play_store(
      track: "internal",
      aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
      validate_only: true,
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true
    )
  end

  desc "Upload to internal testing — binary and changelog only"
  lane :internal do
    build
    upload_to_play_store(
      track: "internal",
      aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
      mapping: "app/build/outputs/mapping/release/mapping.txt",
      release_status: "completed",
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true
    )
  end

  desc "Upload to open testing (beta) with full metadata"
  lane :beta do
    build
    upload_to_play_store(
      track: "beta",
      aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
      metadata_path: "./fastlane/metadata/android",
      mapping: "app/build/outputs/mapping/release/mapping.txt",
      release_status: "completed"
    )
  end

  desc "Upload to a named closed track (must already exist in Play Console)"
  lane :closed do |options|
    build
    upload_to_play_store(
      track: options.fetch(:track, "alpha"),
      aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
      mapping: "app/build/outputs/mapping/release/mapping.txt",
      release_status: "completed",
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true
    )
  end

  desc "Staged 10% production rollout with full metadata"
  lane :production_staged do
    build
    upload_to_play_store(
      track: "production",
      aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
      metadata_path: "./fastlane/metadata/android",
      mapping: "app/build/outputs/mapping/release/mapping.txt",
      release_status: "inProgress",
      rollout: "0.1",                  # required when release_status is inProgress
      in_app_update_priority: 2,       # 0-5; cannot be changed after rollout starts
      changes_not_sent_for_review: false
    )
  end

  desc "Increase the production rollout fraction, no new binary"
  lane :bump_rollout do |options|
    upload_to_play_store(
      track: "production",
      version_code: options.fetch(:version_code).to_i,
      release_status: "inProgress",
      rollout: options.fetch(:rollout),   # e.g. "0.5"
      skip_upload_apk: true,
      skip_upload_aab: true,
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true,
      skip_upload_changelogs: true
    )
  end

  desc "Halt the current production rollout"
  lane :halt do |options|
    upload_to_play_store(
      track: "production",
      version_code: options.fetch(:version_code).to_i,
      release_status: "halted",
      skip_upload_apk: true,
      skip_upload_aab: true,
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true,
      skip_upload_changelogs: true
    )
  end

  desc "Promote an existing build from internal to production"
  lane :promote do |options|
    upload_to_play_store(
      track: "internal",
      track_promote_to: "production",
      version_code: options.fetch(:version_code).to_i,
      release_status: "completed",
      skip_upload_apk: true,
      skip_upload_aab: true,
      skip_upload_metadata: true,
      skip_upload_images: true,
      skip_upload_screenshots: true,
      skip_upload_changelogs: true
    )
  end

  desc "Push metadata, images, and screenshots only — no binary"
  lane :listing do
    upload_to_play_store(
      track: "production",
      metadata_path: "./fastlane/metadata/android",
      skip_upload_apk: true,
      skip_upload_aab: true,
      skip_upload_changelogs: true
    )
  end
end
```

Invoke:

```bash
bundle exec fastlane android internal
bundle exec fastlane android production_staged
bundle exec fastlane android bump_rollout version_code:143 rollout:0.5
bundle exec fastlane android promote version_code:143
bundle exec fastlane android closed track:qa-team
```

`track_promote_to`, the `gradle` action arguments, and
`SharedValues::GRADLE_AAB_OUTPUT_PATH` are `[unverified]`; if a lane errors on an unknown
option, check `fastlane action upload_to_play_store`.
