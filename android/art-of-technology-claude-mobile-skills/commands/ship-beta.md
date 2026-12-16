---
name: ship-beta
description: Build, sign, verify, and upload a beta to TestFlight and/or the Play internal track, picking the platform from the repo or from an argument. Validates before uploading, derives the build number from the store rather than a counter, uploads mapping files and symbols, and stops before anything externally visible — no external testers, no production, no review submission.
when_to_use: Use for "ship a beta", "upload to TestFlight", "push a build to internal testing", "get this to the testers", "cut a beta build", or any request to get a build in front of an internal audience.
argument-hint: "[ios|android|both] [notes]"
arguments: platform notes
allowed-tools: Read Grep Glob
---

Get a signed build to internal testers on one or both stores. Start at source, end at a build visible
to your own team — and stop there.

Platform: `$platform` if given; otherwise detect from the repo and do every platform present.
Tester-facing "What to Test" text: `$notes` if given; otherwise draft it from the commits since the
last beta and show it before uploading.

**Read `skills/release-automation/SKILL.md` before the first action.** The upload leg is where
credentials decide the outcome and where numbers get consumed.

## Preconditions

Check all of these before building. Each one fails late and with a misleading error if skipped.

- **Credentials present and valid.** Not just present. Run the checks in
  `skills/release-automation/references/credentials.md` §3:
  - Play → `fastlane run validate_play_store_json_key json_key:…`
  - Apple → `xcrun altool --validate-app …` against any existing `.ipa`, or confirm the `.p8` is in a
    searched directory with the key **team-scoped**
- **The app record exists** in App Store Connect / Play Console. Neither API can create one.
- **iOS only: the host is macOS with a real Xcode.** `uname -s` must print `Darwin` and
  `xcode-select -p` must be an `Xcode.app` path. There is no Linux, Docker, or WSL path to a signed
  `.ipa` — if the host is Linux, say so and stop. Android can still proceed.
- **A clean-enough working tree** that the artifact is reproducible from a commit. Report the SHA.
- Play: if the app has never had a live release, only **draft** releases are accepted. Plan for that
  rather than discovering it at commit time.

## What it changes

| On disk | In the world |
| :--- | :--- |
| Version/build number in the project file | A build in TestFlight (internal) and/or on the Play `internal` track |
| `build/` artifacts, `mapping.txt`, native symbols, dSYMs | A **consumed** build number / `versionCode` — permanently |
| Optionally a version-bump commit, if asked | Play: a committed edit |

It does **not** touch external testers, public links, production, review submission, or store
metadata.

## Steps

### 1. Verify credentials, then discover

Credentials first — every downstream error is misleading until authentication passes. Then
`android describe` / `xcodebuild -list -json`, and read the current version state.

### 2. Derive the build number from the store

```bash
fastlane run app_store_build_number app_identifier:"$BUNDLE_ID" version:"$VERSION"   # iOS
```

Then `CURRENT_PROJECT_VERSION` = that + 1. For Play, `versionCode` must be strictly higher than every
code ever uploaded on **any** track.

**Never use a git commit count or a local counter.** It drifts from what the store has seen, and a
collision costs a rebuild — on iOS the number is inside the signed binary.

### 3. Build and sign

Hand to `android-build-sign` and/or `ios-build-sign` and let them run their own verification. Do not
re-derive signing here.

**Do not report a build as done without the identity:**

- iOS — the `Authority=` line from `codesign -dv --verbose=4`. It must read `Apple Distribution:`, not
  `Apple Development:`.
- Android — the certificate fingerprint from `keytool -printcert -jarfile`, compared against Play
  Console → Release → Setup → App signing → Upload key certificate.

Keep `mapping.txt`, native debug symbols, and `dSYMs/` beside the artifact. The dSYMs are **not** inside
the `.ipa`, and without them this build's crash reports can never be symbolicated.

### 4. Validate before uploading

```bash
xcrun altool --validate-app -f build/export/MyApp.ipa -t ios \
  --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID" --output-format xml
```

A minute, no build number consumed, and it catches most ITMS errors before one burns. Skipping it is
never the fast path.

Android: `bundletool get-size total` against the 4 GB single-install cap, and re-confirm the signing
certificate.

### 5. Upload

**iOS** — `altool --upload-app` or `fastlane pilot`, then wait for Apple to finish processing. The
build is not addressable by any other tool until processing completes. Set
`uses_non_exempt_encryption` at upload to avoid the export-compliance prompt stranding the build.

**Android** — insert edit → upload AAB → upload `mapping.txt` (`proguard`) and native symbols
(`nativeCode`) **in the same edit** → commit. Nothing is live until commit succeeds.

Pass the **retained version codes** explicitly. Omitting older codes de-lists them, silently.

### 6. Distribute internally only

**iOS** — an internal TestFlight group: App Store Connect users on your team, instant, and **no Beta
App Review**.

**GATE, and this is the one people trip over:** adding the **first** build to any group sends it to
Beta App Review. For an internal group that is not the case, but the boundary is worth stating out
loud. Anything external — an external group, a public link, an email invite — is externally visible and
needs approval. This command does not do it.

**Android** — the `internal` track only. Promotion to `alpha`/`beta`/`production` is
`/mobile-release:ship-release`.

### 7. Report

Version, build number, upload path, artifact size, signing identity, resulting state, and the single
next action.

## Where it stops

- **At an internal audience.** No external testers, no public link, no open testing, no production.
- Before any review submission.
- Before any store metadata push — `deliver` overwrites store metadata from local files and is not part
  of a beta.
- On the first failure, without retrying. A failed upload at the same build number **cannot** succeed;
  diagnose, bump, rebuild. Read `skills/release-automation/references/idempotency.md` §3 before any
  recovery action.

## If it fails

Do not retry the same call. Match the symptom in the publish skill's troubleshooting table first, then:

| Symptom | Action |
| :--- | :--- |
| Upload rejected | Bump the build number and rebuild. The number is spent |
| Play `403` right after setup | Grant propagation. Wait a few minutes, retry **once** |
| Build uploaded, never appears | Still processing, or export compliance is pending. Wait for the email; check the compliance prompt |
| Invalid binary, no explanation | The reason arrives by **email**, not in the UI. Read it, fix, bump, re-upload |
| Play edit expired | Insert a fresh edit. Never re-commit an old one |

## Output

```
### Beta — com.example.notes

| Platform | Artifact | Version | Build | State |
|---|---|---|---|---|
| iOS | Notes.ipa 42.8 MB | 2.7.0 | 143 | TestFlight internal "Core team" (9 testers) |
| Android | app-release.aab 18.4 MB | 2.7.0 | 143 | Play `internal`, edit 0771… committed |

Signing: Apple Distribution: Example Ltd (ABCDE12345) · upload cert SHA-256 3A:1F:…:C9:2E
Kept: mapping.txt 1.2 MB · native-debug-symbols.zip 44 MB · 3 dSYMs 61 MB
Validation: passed, 0 errors, 1 warning — FirebaseCrashlytics 10.4 predates its privacy manifest;
it uploaded, but a version submission will be held.

Not done: no external testers, no review submission, no store metadata touched, production untouched.
Next: /mobile-release:preflight before /mobile-release:ship-release.
```
