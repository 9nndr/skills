# The Fastfile, annotated

The runnable file is `references/Fastfile`. This page explains what each part is for and, more
importantly, **which option keys are verified and which are guesses**.

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

---

## Appfile

```ruby
# fastlane/Appfile
app_identifier("com.example.myapp")
team_id("ABCDE12345")            # Developer Portal team
itc_team_id("123456789")         # App Store Connect team — only needed on multi-team accounts
```

`[unverified]` as a file format (fastlane's docs site was unreachable during research), though it is
the universally used shape. If a lane cannot find the app, set `app_identifier` explicitly in the
action call instead of relying on the Appfile.

---

## `before_all` → `setup_ci`

`[verified: fastlane/lib/fastlane/actions/setup_ci.rb]`

`setup_ci`:

1. Runs only when `Helper.ci?` is true, or with `force: true`.
2. Skips entirely on non-macOS agents.
3. Skips if `MATCH_KEYCHAIN_NAME` is already set.
4. Otherwise creates a temporary keychain with an **empty password** and sets `MATCH_KEYCHAIN_NAME`
   and `MATCH_KEYCHAIN_PASSWORD=""`.
5. **Sets `MATCH_READONLY=true`.**

Point 5 catches people out: after `setup_ci`, match is read-only whether or not you asked for it.
On a runner that genuinely needs to create a profile, that is a failure you have to opt out of
deliberately. Signing itself is `ios-build-sign`'s subject.

---

## Build numbering

```ruby
increment_build_number(
  build_number: app_store_build_number(api_key: api_key, live: false) + 1,
  xcodeproj:    "MyApp.xcodeproj"
)
```

`app_store_build_number` supports the API key `[verified]`. Asking App Store Connect is the only
reliable source: a local counter drifts the moment a build is uploaded from a developer's machine,
from Xcode Cloud, or from a re-run of a failed job.

`live: false` reads the highest build in processing/TestFlight rather than the released version —
which is what you must exceed.

---

## `build_app` (gym)

Verified gym option keys `[verified: gym/lib/gym/options.rb]`:

```
workspace  project  scheme  clean  output_directory  output_name  configuration
codesigning_identity  skip_package_ipa  export_method  export_options  export_xcargs
skip_build_archive  archive_path  derived_data_path  result_bundle  buildlog_path  sdk
destination  export_team_id  xcargs  xcconfig  suppress_xcode_output  xcodebuild_formatter
disable_xcpretty  include_symbols  catalyst_platform  installer_cert_name  build_path
toolchain  build_timing_summary  silent  app_name  skip_archive  skip_codesigning
skip_package_pkg  include_bitcode  result_bundle_path  xcpretty_test_format  xcpretty_formatter
```

Two traps:

- **`export_method: "app-store"`** — gym still uses the legacy name. `xcodebuild`'s own current
  value is `app-store-connect`; the old names became deprecated aliases (`app-store` →
  `app-store-connect`, `ad-hoc` → `release-testing`, `development` → `debugging`) `[snippet]`. Do
  not "fix" gym's `export_method` to the new spelling without checking `fastlane action build_app`.
- **`manageAppVersionAndBuildNumber: false`** in `export_options`. Left at its default, Xcode may
  bump the build number during export, so the number you uploaded is not the number you set. This
  key is `[unverified]` (absent from the only ExportOptions key dump readable during research) but
  is widely used and harmless if ignored.

Every embedded bundle — app extensions, widgets, watch app, App Clip — needs its own entry in
`provisioningProfiles` under manual signing, or export fails.

---

## `upload_to_testflight` (pilot)

Verified option → env var `[verified: pilot/lib/pilot/options.rb]`:

| Option | Env var |
|---|---|
| `app_identifier` | `PILOT_APP_IDENTIFIER` |
| `ipa` | `PILOT_IPA` |
| `changelog` | `PILOT_CHANGELOG` |
| `beta_app_description` | `PILOT_BETA_APP_DESCRIPTION` |
| `beta_app_feedback_email` | `PILOT_BETA_APP_FEEDBACK` |
| `demo_account_required` | `DEMO_ACCOUNT_REQUIRED` |
| `beta_app_review_info` | `PILOT_BETA_APP_REVIEW_INFO` |
| `skip_submission` | `PILOT_SKIP_SUBMISSION` |
| `skip_waiting_for_build_processing` | `PILOT_SKIP_WAITING_FOR_BUILD_PROCESSING` |
| `distribute_external` | `PILOT_DISTRIBUTE_EXTERNAL` |
| `notify_external_testers` | `PILOT_NOTIFY_EXTERNAL_TESTERS` |
| `groups` | `PILOT_GROUPS` |
| `expire_previous_builds` | `PILOT_EXPIRE_PREVIOUS_BUILDS` |
| `uses_non_exempt_encryption` | `PILOT_USES_NON_EXEMPT_ENCRYPTION` |
| `distribute_only` | `PILOT_DISTRIBUTE_ONLY` |
| `wait_processing_timeout_duration` | `PILOT_WAIT_PROCESSING_TIMEOUT_DURATION` |
| `reject_build_waiting_for_review` | `PILOT_REJECT_PREVIOUS_BUILD` |

The **inner keys** of the `beta_app_review_info` hash (`contact_email`, `demo_account_name`, …) are
`[unverified]` — only the outer option name was read from source. Run
`fastlane action upload_to_testflight` to print the current schema before wiring secrets into it.

Notes on the ones that change behaviour:

- **`distribute_external: true` + `groups:`** is what sends the first build of each named group to
  **Beta App Review**. Without groups, external distribution has no destination.
- **`notify_external_testers`** controls the email to external testers only. Whether internal
  testers are notified automatically is `[unverified]`.
- **`skip_waiting_for_build_processing: true`** makes the lane finish before Apple has validated the
  binary, so processing failures arrive by email instead of failing the job. Only use it when a
  later job polls.
- **`distribute_only: true`** distributes a build already in App Store Connect without uploading —
  this is the `distribute_existing` lane, and it is the right tool for promoting yesterday's build
  to a new group.
- **`expire_previous_builds`** expires older builds on upload. Convenient, and irreversible for
  testers mid-session.
- **`uses_non_exempt_encryption: false`** answers the export-compliance question up front. Correct
  when the app uses only standard HTTPS/URLSession. If the app ships custom encryption, leave it
  unset and answer honestly — this maps to `ITSAppUsesNonExemptEncryption` in Info.plist.

---

## `upload_to_app_store` (deliver)

deliver's option keys were **not** read from source during research. Treat everything in the
`release` lane's `upload_to_app_store` call as `[unverified]` except the shape shown in fastlane's
own documented examples. Verify with:

```bash
fastlane action upload_to_app_store
```

What each one is intended to do:

| Option | Effect | Risk |
|---|---|---|
| `metadata_path` | Reads the store listing from `fastlane/metadata/<locale>/*.txt` | **Overwrites App Store Connect.** Omit it to upload the binary only |
| `screenshots_path` | Reads screenshots from `fastlane/screenshots` | Same — see the `store-screenshots` skill for the tree layout |
| `submit_for_review` | Creates and submits the review submission | Submits whatever metadata is currently set, compliant or not |
| `force` | Skips the interactive HTML preview | Required on CI; removes your last chance to catch a metadata mistake |
| `automatic_release` | `false` = manual release after approval | — |
| `phased_release` | Staged rollout to existing users | `[unverified]` option name |
| `precheck_include_in_app_purchases` | Runs precheck over IAP metadata | precheck does not support the API key for IAP `[verified]`, so this needs an Apple ID |
| `submission_information` | Answers the IDFA and export-compliance questions | Wrong answers here are a rejection, not a warning |

fastlane's own canonical release lane, for comparison
`[verified: fastlane docs getting-started/ios/appstore-deployment.md]`:

```ruby
lane :release do
  capture_screenshots
  sync_code_signing(type: "appstore")
  build_app(scheme: "MyApp")
  upload_to_app_store
  slack(message: "Successfully uploaded a new App Store build")
end
```

`upload_to_app_store` picks up the generated screenshots and binary automatically `[verified]`.

---

## Running it

```bash
bundle exec fastlane beta
bundle exec fastlane release
bundle exec fastlane distribute_existing build_number:143 groups:"Public beta"

fastlane lanes                            # list what this Fastfile actually defines
fastlane action upload_to_testflight      # print an action's real option schema
```

Pin fastlane in a `Gemfile` and always invoke through `bundle exec`. An unpinned fastlane on CI
changes option behaviour between runs, which is indistinguishable from an Apple-side change.
