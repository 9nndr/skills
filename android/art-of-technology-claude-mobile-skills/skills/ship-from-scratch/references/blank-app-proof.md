# Proving the pipeline on a blank app

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`. Nothing here was
executed — no Android SDK, no Xcode, no developer accounts in the authoring environment.

The claim this phase tests: **the release path works end to end, for this account, this identifier,
this signing material, and this machine.** Not "the code compiles". Roughly every release problem
worth fearing shows up here, and here it costs an afternoon.

## Why a blank app is the right payload

- It builds in seconds, so a signing round-trip is a minute, not an hour. You will do a dozen of them.
- It has no permissions, no SDKs, no data collection and no login wall, so a failure is unambiguously a
  *pipeline* failure. On a finished app, every error has three plausible causes.
- It has nothing worth protecting, so you can be reckless with version numbers — and you will burn
  several, because a burned `versionCode` is burned for the life of the app `[verified]` and a spent
  iOS build number cannot be re-uploaded `[verified]`.
- It can be uploaded before the product exists, which is the whole point: the account and review gates
  start their clocks now rather than after feature work.

## Producing the shell

**Android** — use the CLI's template rather than hand-rolling:

```bash
android create --name="Tallyhoo" -o ./android
cd android && android describe --project_dir=.
```

`android create` needs `--name`; `--list` shows templates; `-o` defaults to `.`. Then set
`applicationId` per `identifiers.md`, set `versionCode = 1` / `versionName = "0.0.1"`, and set
`compileSdk`/`targetSdk` to the current Play floor — from **2026-08-31**, API **36** for phone/tablet
`[verified]`. Use `android describe` for artifact paths; never hardcode
`app/build/outputs/...` and never `find` for `*.apk` `[verified]`. Full detail: `../../android-cli`.

**iOS** — an Xcode single-view app from the template, on macOS. Then, before anything else:

- set `PRODUCT_BUNDLE_IDENTIFIER` to the chosen id
- **share the scheme** (it must live in `xcshareddata/xcschemes/`, or CI sees no scheme at all
  `[verified]`) and confirm its Archive action uses **Release**
- set `MARKETING_VERSION = 0.0.1`, `CURRENT_PROJECT_VERSION = 1`
- set `TARGETED_DEVICE_FAMILY` honestly. The template default `1,2` declares iPad, which makes 13"
  iPad screenshots mandatory in App Store Connect and invites an iPad-layout rejection `[verified]`.
  If this is an iPhone app, set `1` now — it is a one-line change today and a screenshot campaign
  later.
- answer `ITSAppUsesNonExemptEncryption` in `Info.plist` so upload does not stall on it

Full discovery commands: `../../ios-build-sign/references/discovery.md`.

**Both** — commit a `.gitignore` that blocks signing material *before* you create any:

```
*.jks
*.keystore
keystore.properties
*.p8
*.p12
*.mobileprovision
*-key.json
fastlane/*.json
```

This repo's own `.gitignore` is the model. It stops the commit; it does not stop a keystore sitting in
a shared working tree, so keep the real material outside the repo entirely.

## The proven-pipeline checklist

Copy this into the project. Phase 3 is not done until every line is ticked, by observation, not by
assumption.

### Android

- [ ] `./gradlew clean bundleRelease` from a **clean checkout** produces an `.aab`
- [ ] `keytool -printcert -jarfile app-release.aab` prints the **upload** certificate, and its
      fingerprint matches Play Console → Release → Setup → App signing `[verified]`
- [ ] Play App Signing is enrolled (required with an AAB, and the AAB is mandatory for new apps since
      August 2021) `[verified]`
- [ ] Upload to the **`internal`** track succeeded and the **edit was committed** — nothing is live
      until commit succeeds `[verified]`
- [ ] `mapping.txt` uploaded for that `versionCode` (and native symbols if there is native code)
      `[verified]`
- [ ] **The app installs from the Play internal-testing opt-in link** on a physical device, and
      launches. Not `adb install`. Not `bundletool install-apks`
- [ ] A second upload at `versionCode = 2` succeeded without touching the Console

### iOS

- [ ] `xcodebuild archive` then `-exportArchive` produces an `.ipa`, with `method` confirmed against
      `xcodebuild -help` on **this** machine rather than a remembered list `[verified]`
- [ ] `codesign` verification quotes an `Authority=` line naming an **Apple Distribution** identity
      `[verified]`
- [ ] `xcrun altool --validate-app` passes before upload — it costs a minute and catches most ITMS
      errors before they burn a build number `[verified]`
- [ ] Upload accepted, and **processing finished**. The build is not addressable by any other tool
      until processing completes `[verified]`
- [ ] The build appears in **TestFlight** and **installs from the TestFlight app** on a physical
      device, and launches
- [ ] A second upload at `CURRENT_PROJECT_VERSION = 2` succeeded

### Both

- [ ] Version and build numbers come from a **rule in the pipeline**, not from a person editing a file
- [ ] The uploads ran **in CI**, triggered by a tag or a manual dispatch — see `ci-and-secrets.md`
- [ ] No secret exists on a laptop; nothing printed a key, a password, or a JSON key into a log
      `[verified: both publish skills forbid this]`
- [ ] Store records carry the final bundle id and nobody wants to change it
- [ ] `app-store-review` and `play-store-listing` have both been run once against the shell, and their
      findings are written down as a backlog rather than fixed

## Deliberately not required at this gate

Do not let these hold up phase 3. They belong to phases 6 and 7.

- A store listing, description, or category
- Screenshots, feature graphic, or promo video
- Data safety form, IARC rating, App Privacy answers
- A privacy policy that says anything true yet (though the URL should exist)
- Anything on an **external** TestFlight group — external groups trigger Beta App Review `[verified]`,
  which is a phase 6 conversation. Internal only for now
- Any track above `internal` on Play

## What each failure at this gate usually means

Do not debug these here — this is a routing table into the skill that owns the fix.

| Symptom | Usually | Go to |
| :--- | :--- | :--- |
| "signed with the wrong key" / "not signed" | The bundle is signed with a key Play does not hold as the upload key | `play-store-publish` troubleshooting |
| "Version code N has already been used" | A collision with any prior upload, including deleted drafts. Codes are never reusable | `android-build-sign/references/versioning.md` |
| "Only releases with status draft may be created on draft app" | The app has never had a live release, so Play accepts only `draft` | `play-store-publish` troubleshooting |
| 401 / 403 on the Play API | Service account not invited, missing app-level access, API not enabled, or the grant has not propagated | `play-store-publish/references/service-account.md` |
| "No profiles for X were found" / `Command CodeSign failed` | Signing identity, profile, or team mismatch | `ios-build-sign/references/troubleshooting.md` |
| `errSecInternalComponent` | A CI keychain that was never unlocked or partitioned | `ios-build-sign/references/ci-keychain.md` |
| "The bundle version must be higher" | Build number not strictly greater than every build uploaded for that marketing version | `ios-build-sign/references/versioning.md` |
| `ITMS-90…` on upload | Validate first; the code identifies the specific defect | `app-store-publish/references/troubleshooting.md` |
| Build stuck in "Processing" for hours | Usually Apple-side; occasionally a malformed archive | `app-store-publish/references/troubleshooting.md` |
| `xcode-select -p` prints `/Library/Developer/CommandLineTools` | Only the CLT is installed; the CLT cannot archive `[verified]` | `ios-build-sign` |
| `uname -s` is not `Darwin` | There is no Linux, Docker, or WSL path to a signed `.ipa` `[verified]` | `ci-and-secrets.md` |

## After the gate

Now write features. The pipeline is a fact rather than a hope, both review clocks are running, the
compliance backlog exists, and every future release is a version bump and a tag.
