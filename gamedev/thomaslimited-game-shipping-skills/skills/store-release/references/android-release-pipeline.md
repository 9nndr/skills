# Android release pipeline

## 1. Create the upload keystore — once, carefully

```bash
keytool -genkeypair -v \
  -keystore upload-keystore.jks \
  -alias upload \
  -keyalg RSA -keysize 2048 -validity 10950 \
  -dname "CN=Your Studio, O=Your Studio, C=VN"
```

- **Validity ≥ 25 years** (10950 days). Google requires the key to outlive 22 Oct 2033; a short
  validity means a forced key migration later.
- Generate a **random password**, do not invent one you will also use elsewhere.
- Store the keystore, the password and the fingerprints in a location **outside the repository** —
  a password manager plus an encrypted backup folder. Print the fingerprints into a README next
  to it:

```bash
keytool -list -v -keystore upload-keystore.jks -alias upload
# record the SHA-1 and SHA-256 — you will need them for Google Sign-In,
# Play App Signing, Firebase, and deep links
```

Add `*.jks`, `*.keystore`, `key.properties` and any `*.env` to `.gitignore` **before** creating
the key, not after.

## 2. Keep the password out of project files

Signing config committed to a repo is the most common secret leak in mobile projects. Pass
credentials through the environment instead.

Gradle:

```kotlin
signingConfigs {
    create("release") {
        storeFile = file(System.getenv("ANDROID_KEYSTORE_PATH") ?: "missing.jks")
        storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")
        keyAlias = System.getenv("ANDROID_KEY_ALIAS")
        keyPassword = System.getenv("ANDROID_KEY_PASSWORD")
    }
}
```

Godot reads the same idea from its own variables, so the committed `export_presets.cfg` holds no
password:

```
GODOT_ANDROID_KEYSTORE_RELEASE_PATH
GODOT_ANDROID_KEYSTORE_RELEASE_USER
GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD
```

In CI, these come from the platform's secret store, with the keystore itself injected as a
base64-encoded secret file.

## 3. Play App Signing

Enrol. Google holds the *app signing key*; you hold an *upload key*. Benefits:

- if you lose the upload key, Google can reset it — without this, a lost key ends the app
- Google can optimize delivery per device

Consequence to remember: the certificate users' devices see is **Google's**, not yours. Any
service that needs a SHA-1 (Google Sign-In, Firebase, App Links) must register the **Play App
Signing certificate**, not just your upload certificate. A build that works when side-loaded and
fails when installed from Play is nearly always this.

## 4. Version numbers

```
versionCode  — integer, strictly increasing, invisible to users, one per upload
versionName  — string shown to users ("1.2.0")
```

- Every upload consumes a `versionCode`, including one that gets rejected.
- Each track must have a version higher than the one below it can promote from; the simplest
  policy is a single monotonic counter across all tracks.
- Derive it in CI (build number, or commit count) so two people cannot pick the same number.

## 5. Build

```bash
./gradlew bundleRelease          # AAB for Play
./gradlew assembleRelease        # APK for direct install / side-load testing
```

For a game engine, export both from the engine's release preset. Keep the APK: you need it for
testers who cannot use Play, and for reproducing device-specific bugs quickly.

Check before uploading:

```bash
jarsigner -verify -verbose -certs app-release.aab | head -5   # expect "jar verified"
# or, for an APK:
apksigner verify --print-certs app-release.apk
unzip -p app-release.aab base/manifest/AndroidManifest.xml | grep -i debuggable   # expect nothing
```

Also confirm the ABIs you intended (`arm64-v8a` is mandatory; `armeabi-v7a` adds older devices and
size) and that the package name matches the Console entry.

## 6. Tracks

| Track | Audience | Propagation | Use for |
|---|---|---|---|
| Internal testing | up to 100 testers by email | minutes | daily builds, IAP testing |
| Closed testing | testers by list or Google Group | hours | the pre-launch cohort; **required** before production for new personal developer accounts |
| Open testing | anyone who opts in | hours | public beta, scale testing |
| Production | everyone | review, then staged rollout | |

Play requires new **personal** developer accounts to run a closed test with a minimum number of
testers for a continuous period before they may apply for production access. Check the current
requirement in Console — it has changed more than once, and it determines your launch timeline
more than your code does.

## 7. Staged rollout

Start at 1–5%. Watch, in Play Console ▸ Quality:

- crash rate and ANR rate versus the previous release
- the "bad behaviour" thresholds that trigger a Play warning
- reviews from the last 24 hours

Halt rather than hope. A halted rollout keeps the previous version live for everyone who has not
updated. There is no way to un-publish an update that reached 100%, so the only rollback is a new,
higher-versioned build made from the previous commit.

## 8. Required forms before production

- App content: privacy policy URL, ads declaration, app access (credentials if anything is behind
  a login or a gate), content rating questionnaire (IARC), target audience and content, data
  safety, government-app and financial-features declarations
- If children are in the target audience, the Families policy set applies — see the `game-ads` and
  `app-auth` skills
- Payments profile complete, tax forms submitted, bank account verified **before** you have
  revenue you cannot withdraw
