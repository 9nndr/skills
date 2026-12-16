---
name: rn-android-release
description: Build a signed, upload-ready React Native Android release (AAB/APK) without the usual keystore, signing, and Gradle traps. Use when the user wants to ship an RN app to the Play Store, generate a release build, set up a keystore, or debug a release-signing problem.
---

# React Native Android Release Pipeline

Shipping a React Native Android release is where most "it works on my machine" setups fall apart. This skill encodes a battle-tested, keystore-safe path from source to an **upload-ready `.aab`**.

## Golden rules (do not skip)

1. **Never regenerate a keystore for an app already on Play.** A new keystore = you can no longer update your own app. Confirm the keystore exists before touching anything.
2. **Never commit the keystore or its passwords to a public repo.** Verify `.gitignore` covers `*.keystore`, `*.jks`, and `android/gradle.properties` (or wherever passwords live) before any `git add`.
3. **A build is not "done" until the artifact is signed with the release key** — verify the signature, do not assume.

## Step 1 — Locate / verify the keystore

```bash
find . -name "*.keystore" -o -name "*.jks" 2>/dev/null
```

If none exists and the app has **never** been published, create one:

```bash
keytool -genkeypair -v -keystore release.keystore \
  -alias upload -keyalg RSA -keysize 2048 -validity 10000
```

Store the key alias + passwords somewhere the user controls (password manager / private note). Remind the user: **lose this file = lose the ability to update the app.**

## Step 2 — Wire signing into Gradle

In `android/gradle.properties` (gitignored) or a local `keystore.properties`:

```properties
MYAPP_UPLOAD_STORE_FILE=release.keystore
MYAPP_UPLOAD_KEY_ALIAS=upload
MYAPP_UPLOAD_STORE_PASSWORD=*****
MYAPP_UPLOAD_KEY_PASSWORD=*****
```

In `android/app/build.gradle`:

```groovy
signingConfigs {
    release {
        if (project.hasProperty('MYAPP_UPLOAD_STORE_FILE')) {
            storeFile file(MYAPP_UPLOAD_STORE_FILE)
            storePassword MYAPP_UPLOAD_STORE_PASSWORD
            keyAlias MYAPP_UPLOAD_KEY_ALIAS
            keyPassword MYAPP_UPLOAD_KEY_PASSWORD
        }
    }
}
buildTypes {
    release {
        signingConfig signingConfigs.release
        minifyEnabled true
        shrinkResources true
        proguardFiles getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro"
    }
}
```

## Step 3 — Bump versions before every release

In `android/app/build.gradle`:
- `versionCode` **must** increase by at least 1 (Play rejects duplicates — the #1 failed-upload cause).
- `versionName` is the human-facing string ("1.5.0").

## Step 4 — Build the upload artifact

```bash
cd android && ./gradlew clean bundleRelease
# artifact: android/app/build/outputs/bundle/release/app-release.aab
```

Prefer **`.aab`** for Play Store. Use `assembleRelease` (`.apk`) only for direct distribution / sideloading.

## Step 5 — Verify the signature (don't trust, verify)

```bash
# confirm it's signed with the release key, not debug
jarsigner -verify -verbose -certs \
  android/app/build/outputs/bundle/release/app-release.aab | head
```

## Common failure modes (and the real fix)

| Symptom | Real cause | Fix |
|---|---|---|
| `Keystore file not found` | Gradle resolves the path relative to `android/app/` | Put the keystore in `android/app/` or use an absolute path |
| Play: "version code already used" | forgot to bump `versionCode` | increment it, rebuild |
| Giant AAR download hangs / OOM on build | pulling prebuilt native AARs over the network | use a `mavenLocal()` init-script so Gradle resolves from the local maven cache instead of re-downloading |
| App installs but crashes only in release | ProGuard/R8 stripped a class used via reflection | add keep rules to `proguard-rules.pro` for the affected library |
| `Duplicate class` at `bundleRelease` | two deps pull the same transitive native lib | add `resolutionStrategy` / exclude the duplicate in `build.gradle` |

## Before you hand it off

- [ ] `versionCode` bumped
- [ ] Built with `bundleRelease`, not debug
- [ ] Signature verified against the release key
- [ ] Keystore + passwords are NOT in git
- [ ] Tested the release build on a real device, not just the emulator
