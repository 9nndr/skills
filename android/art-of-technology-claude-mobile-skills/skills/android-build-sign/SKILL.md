---
name: android-build-sign
description: Takes an Android source tree to a signed, uploadable release artifact. Covers Gradle project and variant discovery, versionCode/versionName management, upload keystore creation with keytool, signingConfigs in build.gradle.kts and build.gradle that read secrets from environment variables or keystore.properties, Play App Signing, bundleRelease vs assembleRelease, R8 mapping files and native debug symbols, bundletool and apksigner verification, and the Play target API level requirement. Use when asked to build a release AAB or APK, set up or repair app signing, create or rotate a keystore, wire an Android release build into CI, or diagnose an upload rejected for the wrong signing key or a reused versionCode.
when_to_use: Trigger on requests like "build a release AAB", "sign the Android app", "create a keystore", "why does Play say my key is wrong", "versionCode already used", "set up the release build in GitHub Actions", "keep the R8 mapping file", or "is this app ready to upload to Play".
---

**Automate this:** `/mobile-release:ship-beta` runs this skill end to end and uploads the result;
`/mobile-release:bootstrap` creates the keystore, `signingConfigs`, and CI workflow from nothing.
Keystore creation is a gated step — see `skills/release-automation` for what an agent may do unattended.

Produce a signed, verified Android release artifact from a source tree. Stop at a verified artifact on disk — this skill does not upload to Play.

Process:

1. Discover the project — wrapper, modules, variants, artifact paths — using **Discover the project** below.
2. Set `versionCode` and `versionName` using `references/versioning.md`. `versionCode` must be a strictly higher integer than every code already uploaded for this package, on any track.
3. Confirm an upload keystore exists. If it does not, create one using **Create the upload keystore** below, and keep it outside the repository.
4. Wire `signingConfigs` into the `release` build type using `references/signing-configs.md` — Kotlin DSL and Groovy, and the four ways to supply the credentials.
5. Confirm the target API level satisfies **Target API level** below before building.
6. Build with `./gradlew bundleRelease`, and collect the artifact, the R8 mapping file, and native debug symbols per `references/build-outputs.md`.
7. Verify the artifact with `references/verification.md` — `bundletool` for an AAB, `apksigner verify --print-certs` for an APK. Never report a build as done without a certificate fingerprint.
8. If Play App Signing is in play — first release, lost upload key, key rotation — read `references/play-app-signing.md`.
9. To run this in CI, use the workflow in `references/github-actions.md`.
10. On any failure, look the error up in `references/troubleshooting.md` before changing the build.

Load only the reference a step actually needs.

## Contents

- [Discover the project](#discover-the-project)
- [Create the upload keystore](#create-the-upload-keystore)
- [Target API level](#target-api-level)
- [Build](#build)
- [Confidence and freshness](#confidence-and-freshness)
- [Output Format](#output-format)

## Discover the project

```bash
# Always drive the wrapper, never a system `gradle` — the wrapper pins the Gradle version.
ls gradle/wrapper/gradle-wrapper.properties && ./gradlew --version

# If gradlew is not executable (repo authored on Windows):
chmod +x ./gradlew

# Modules
./gradlew projects

# Every task on the application module, including per-variant assemble*/bundle* tasks
./gradlew :app:tasks --all

# Just the variant-producing tasks
./gradlew :app:tasks --all | grep -iE '^(assemble|bundle)[A-Z]'
```

Read, in this order: `settings.gradle[.kts]` (module list), `gradle/libs.versions.toml` or the root
build file (AGP and Kotlin versions — they decide the required JDK), and the application module's
`build.gradle[.kts]` (`applicationId`, `versionCode`, `versionName`, `minSdk`/`targetSdk`/`compileSdk`,
`signingConfigs`, `buildTypes`, `productFlavors`, `isMinifyEnabled`).

If Google's Android CLI is installed, use it to locate artifacts instead of guessing paths:

```bash
command -v android && android describe --project_dir=.
```

`android describe` emits JSON naming the project's build targets and their output artifact
locations. The CLI has **no signing and no publishing verbs** — everything below still applies.
See the `android-cli` skill in this plugin for installation and the rest of its commands.

## Create the upload keystore

```bash
mkdir -p ~/.android-keystores
keytool -genkeypair -v \
  -keystore ~/.android-keystores/myapp-upload.jks \
  -storetype PKCS12 \
  -alias upload \
  -keyalg RSA -keysize 2048 \
  -validity 10000 \
  -dname "CN=My App, OU=Mobile, O=My Company, L=Berlin, C=DE"
```

`keytool` then prompts for the store password. Pass `-storepass`/`-keypass` only when the value comes
from a secret manager in a script — on a command line they land in shell history and the process table.

Export the certificate to register with Play:

```bash
keytool -export -rfc \
  -keystore ~/.android-keystores/myapp-upload.jks \
  -alias upload \
  -file upload-certificate.pem
```

Rules:

- **The keystore never goes in the repository.** This plugin's `.gitignore` blocks `*.jks`,
  `*.keystore`, `keystore.properties`, and `*.pem`, but that only stops the commit — a keystore in a
  working tree is still a keystore on a shared machine. Keep it in `~/.android-keystores/`, a password
  manager, or a CI secret, and nowhere else.
- `-validity 10000` is about 27 years. Play requires the key to be valid until at least
  **October 22, 2033**; 25+ years is recommended.
- Back up the file and both passwords in two independent places. A lost *upload* key is recoverable
  through Play App Signing (`references/play-app-signing.md`); a lost *app signing* key on an app not
  enrolled in Play App Signing is not recoverable at all — the app must be republished under a new
  package name.
- `-genkeypair` is the current spelling. Google's docs still show the older `-genkey` alias; the two
  are identical.

## Target API level

From `https://developer.android.com/google/play/requirements/target-sdk`:

Starting **August 31, 2026**, new apps and app updates must target:

| Form factor | Minimum target API |
|---|---|
| Phone / tablet / default | Android 16 — API level 36 |
| Wear OS | Android 15 — API 35 |
| Android Automotive OS | Android 15 — API 35 |
| Android TV | Android 14 — API 34 |
| Android XR | Android 14 — API 34 |

Existing published apps that are not being updated must target **Android 15 (API 35)** or higher to
stay available to new users on devices running an OS newer than the app's target. Apps targeting API
34 or lower are only discoverable and installable on devices running the same or a lower Android OS
version. Exceptions to that existing-app rule: Wear OS, Android TV, and Android XR at API 33 or
lower; Android Automotive OS at API 31 or lower.

An extension to **November 1, 2026** can be requested per app through a form in Play Console.

For a phone/tablet app shipping now, set `targetSdk = 36` and `compileSdk = 36`.

## Build

```bash
./gradlew clean bundleRelease      # .aab — what Play wants
./gradlew clean assembleRelease    # .apk — sideloading, other stores, device smoke tests
```

Every app created after **August 2021** must publish an app bundle, and publishing an AAB requires
Play App Signing. Reach for `assembleRelease` only for distribution outside Play or for local
testing. Flavored projects use the variant name: `./gradlew :app:bundleProdRelease`.

Output paths, R8/`minifyEnabled` and the mapping file, and `ndk.debugSymbolLevel` for native symbols
are in `references/build-outputs.md`.

## Confidence and freshness

Research date for this skill: **2026-08-05**.

Confidence marks used throughout this skill and its references: `[verified]` — read off a primary vendor source on 2026-08-05. `[snippet]` — secondary source only, plausible but unconfirmed. `[unverified]` — not confirmed anywhere; run the check given before relying on it.

Unlike its siblings, this skill carries almost no marks, because almost everything in it was read
off a first-party source: `developer.android.com` for the target-SDK requirements and the AGP,
`keytool`, `apksigner`, `zipalign` and `bundletool` documentation, and Play Console Help for the
signing and upload rules. The one claim that could not be pinned down is flagged in place — see the
AGP-version caveat at the end of `references/build-outputs.md`.

Nothing here was executed: the authoring environment had no Android SDK build-tools. Treat the
first real run as the test, and prefer what the tool prints over what this page says.

## Output Format

Report the artifact, the identity it was signed with, and the numbers someone needs before uploading.
Never claim a build succeeded without a certificate fingerprint. State plainly what was *not* done.

Example output:

### Release build — com.example.myapp

**Artifact:** `app/build/outputs/bundle/release/app-release.aab` — 18.4 MB on disk
**Estimated download:** 11.9 MB min / 14.2 MB max (`bundletool get-size total`)
**versionCode:** 412 (previous upload was 411)
**versionName:** 3.7.0
**Variant:** `release` — `minifyEnabled = true`, `shrinkResources = true`, `compileSdk`/`targetSdk` 36, `minSdk` 24

**Signing** — `keytool -printcert -jarfile` on the bundle:

```
Owner: CN=My App, OU=Mobile, O=My Company, L=Berlin, C=DE
SHA-1:   8F:2B:6C:1D:4A:90:33:E7:B5:0C:22:AE:71:98:4D:F0:3C:6B:11:52
SHA-256: 3A:1F:...:C9:2E
Valid until: Fri Dec 21 11:04:18 CET 2052
```

This is the **upload** certificate registered at Play Console → Release → Setup → App signing, not
the app signing certificate — Google strips this signature and re-signs the delivered APKs.

**Kept alongside the artifact (both must be uploaded with this versionCode):**

- `app/build/outputs/mapping/release/mapping.txt` — 1.2 MB
- `app/build/outputs/native-debug-symbols/release/native-debug-symbols.zip` — 44 MB

**Device check:** built with `bundletool build-apks --connected-device` and installed with
`bundletool install-apks` on a Pixel 8 / API 35. App launched, no crash.

**Not done:** nothing was uploaded to Play, and no track was touched. The keystore stayed at
`~/.android-keystores/myapp-upload.jks` and was not copied into the repository.

End of example.
