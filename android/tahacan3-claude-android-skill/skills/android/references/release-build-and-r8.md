# Release builds and R8

## Turn R8 on early

```kotlin
release {
    isMinifyEnabled = true
    isShrinkResources = true
    proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
}
```

One app went from a 29 MB to an 11.9 MB APK and cold start from 0.8-0.9 s to 0.5-0.6 s on an emulator. Debug builds
are much slower than release (2.7-2.9 s there); never judge startup speed on a debug build.

## What R8 breaks, and how it showed up

R8 removes code and resources it cannot see being used. Anything reached **by name** is invisible to it:
`Resources.getIdentifier`, reflection, `Class.forName`, JSON or serialization libraries that use reflection,
libraries that instantiate classes from strings.

Real cases:

- **Google sign-in failed only in release.** The web client id was looked up with `getIdentifier`, and resource
  shrinking deleted it. Fix: `res/raw/keep.xml` with `tools:keep="@string/default_web_client_id"`.
- **Background work never started.** WorkManager creates its `InputMerger` by name; R8 removed the constructor. Fix:
  `-keep class * extends androidx.work.InputMerger { public <init>(); }`.
- **Images chosen by name** (a drawable name built from data, e.g. `"card_$id"`) need the same protection:
  `tools:keep="@drawable/card_*"`.

Neither of the first two crashed the app; they only logged errors. **After enabling R8 or adding anything looked up by
name, walk the app on an emulator and read the log, not just the crash count.**

Keep rules should be narrow and commented with the reason. Libraries ship their own consumer rules; add rules only
for your own reflective access. Keep line numbers readable in crash reports:

```
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile
```

## Testing a release build locally

`assembleRelease` without a signing config produces `app-release-unsigned.apk`, which cannot be installed. Sign it
with the debug key so it also installs over a debug build (same signature, data kept):

```bash
bash scripts/sign_with_debug_key.sh app/build/outputs/apk/release/app-release-unsigned.apk /tmp/app-release-debugsigned.apk
adb -s emulator-5554 install -r /tmp/app-release-debugsigned.apk
```

The script runs `zipalign -p 4` then `apksigner sign` with `~/.android/debug.keystore` (alias `androiddebugkey`,
password `android`). A release build is not debuggable: `run-as` stops working for that install, so back up app
data from the debug build first (`device-testing.md`).

## A small debug APK without touching the project

Chat file transfers are often capped around 30 MiB; a debug APK with Compose, Firebase and assets can be ~38 MB. To get
a debug-signed, debuggable APK with R8 (about half the size) without editing the build files, pass a Gradle init
script:

```groovy
// shrink-debug.gradle
allprojects { p ->
    p.plugins.withId('com.android.application') {
        def a = p.extensions.getByName('android')
        a.buildTypes.getByName('debug') { t ->
            t.minifyEnabled = true
            t.shrinkResources = true
            t.proguardFiles(a.getDefaultProguardFile('proguard-android-optimize.txt'), p.file('proguard-rules.pro'))
        }
    }
}
```

```bash
rm -rf app/build/outputs/apk/debug app/build/intermediates/incremental/packageDebug   # stale incremental packaging left gaps
./gradlew --init-script shrink-debug.gradle :app:assembleDebug
```

Debug-only features stay available, which is the point when a tester needs them. Check it on an emulator before
sending.

## Signing for Play

- Use **Play App Signing**: you sign uploads with an upload key; Google re-signs with the app signing key. Keep the
  upload keystore and its passwords outside the repo and backed up.
- Ship an Android App Bundle (`bundleRelease`) to Play; APKs are for local testing.
- After the first upload, copy the **app signing key** SHA-1 and SHA-256 from Play Console into Firebase (Google
  sign-in) and into `assetlinks.json` (App Links). Keep the debug fingerprint in Firebase for development, but remove
  it from the production `assetlinks.json`.
- `versionCode` must increase with every upload.

## Measure

```bash
adb -s emulator-5554 shell am force-stop <package>
adb -s emulator-5554 shell am start -W -n <package>/<activity>   # TotalTime = cold start in ms
```

Run it several times and report the median. Record APK size per release so regressions are visible.
