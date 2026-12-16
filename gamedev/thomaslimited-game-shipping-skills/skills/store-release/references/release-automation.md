# Release automation

## What to automate, in payoff order

1. **Version bump** — removes the "two builds with the same versionCode" class of failure
2. **Build + sign** with secrets from the CI secret store
3. **Upload to internal testing / TestFlight** on merge to the release branch
4. **Listing text and screenshots**
5. **Promotion between tracks and staged rollout**

Stop after step 3 if the team is one person shipping monthly. Steps 4–5 pay off when listings are
localized or releases are weekly.

## fastlane

The default for both platforms, and worth adopting even if you only use two lanes.

```ruby
platform :android do
  lane :internal do
    gradle(task: "bundle", build_type: "Release")
    upload_to_play_store(
      track: "internal",
      aab: "app/build/outputs/bundle/release/app-release.aab",
      json_key: ENV["PLAY_SERVICE_ACCOUNT_JSON_PATH"],
      skip_upload_metadata: true, skip_upload_images: true
    )
  end

  lane :promote do
    upload_to_play_store(track: "internal", track_promote_to: "production",
                         rollout: "0.05", skip_upload_aab: true)
  end
end

platform :ios do
  lane :beta do
    match(type: "appstore", readonly: true)
    increment_build_number(build_number: ENV["CI_BUILD_NUMBER"])
    build_app(scheme: "App")
    upload_to_testflight(api_key_path: ENV["ASC_KEY_JSON"])
  end
end
```

Useful actions beyond the obvious: `supply` (Play metadata and images), `deliver` (App Store
metadata), `snapshot`/`screengrab` (screenshots per device and locale), `frameit` (device frames),
`match` (shared signing identity), `pilot` (TestFlight).

## Credentials you need, and how to hold them

| Credential | Purpose | Storage |
|---|---|---|
| Play service account JSON | upload builds and metadata | CI secret; grant the minimum Play Console role that permits release management |
| Upload keystore + password | sign Android | keystore base64 in CI secret file, password in CI secret, master copy in a password manager and an offline backup |
| App Store Connect API key (`.p8`) | upload, TestFlight, metadata | CI secret; it cannot be re-downloaded after creation |
| `match` passphrase + repo deploy key | shared iOS signing | CI secret |

Rules that prevent the predictable incident:

- **Nothing in the repository.** Not in a `.env`, not base64'd in a YAML, not "temporarily".
- Add `*.jks`, `*.keystore`, `*.p8`, `*.p12`, `*service-account*.json`, `key.properties` to
  `.gitignore` at project creation.
- Scan the diff for secrets before every push — `gitleaks`, `trufflehog`, or a pre-commit hook.
  Once a key reaches a remote, rotating it is the only real fix.
- Use per-purpose service accounts with the narrowest role, so revoking one does not stop
  everything.
- Rotate when someone leaves the project.

## A CI shape that works

```yaml
on:
  push:
    tags: ["v*"]

jobs:
  android:
    steps:
      - checkout
      - decode keystore from secret → runner-local file
      - export ANDROID_KEYSTORE_* env from secrets
      - build AAB with versionCode = run number
      - verify signature (fail the job if not "jar verified")
      - upload to internal testing
      - upload the AAB + mapping file as build artifacts
  ios:
    runs-on: macos
    steps:
      - checkout
      - match (readonly)
      - build, validate, upload to TestFlight
```

Details that matter:

- **Fail the job on a failed signature verification.** Catching it here is free; catching it after
  the upload costs a versionCode.
- **Keep the mapping/dSYM files** as artifacts, one per release, forever. Without them a crash
  report from a three-month-old version is unreadable.
- Delete the decoded keystore at the end of the job, and never echo secrets — mask them.
- Tag-triggered releases give you a reliable link from a store version to a commit.

## Release notes

Generate from commits only if your commit messages are written for humans. Otherwise keep a
hand-written `What's New` per release — it is four lines, and it is read by more people than any
other text you write that week. See the `store-listing` skill for tone.

## Post-release monitoring

Automate the check, not just the upload:

- crash-free rate versus the previous version (Crashlytics, Sentry, or Play Console vitals)
- ANR rate on Android — Play enforces thresholds and will suppress a bad app in search
- first-day review sentiment
- IAP success rate, if you sell anything — a signing or product misconfiguration shows up here
  before it shows up in revenue

Set the staged-rollout halt criteria in advance, in writing. Deciding "is 0.9% crash rate bad?"
during the incident is how bad releases reach 100%.
