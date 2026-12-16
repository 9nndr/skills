# Build tasks, outputs, R8, and native symbols

## bundleRelease vs assembleRelease

| | `bundleRelease` | `assembleRelease` |
|---|---|---|
| Produces | `.aab` (Android App Bundle) | `.apk` |
| Play accepts it | yes — required for apps created after August 2021 | only for apps created before August 2021, or private apps published through the Managed Play iframe |
| Splitting | Play generates per-device APKs from the bundle | you ship one APK, or configure `splits { }` yourself |
| Signing | your upload key; Play re-signs the delivered APKs | your key is the final signature |
| Verify with | `bundletool`, `keytool -printcert -jarfile`, `jarsigner` | `apksigner` |
| Use for | every Play upload | sideloading, other stores, device smoke tests, QA distribution |

`.obb` expansion files are **not supported by app bundles at all**. Replace them with Play Feature
Delivery (dynamic feature modules) or Play Asset Delivery (asset packs).

```bash
./gradlew clean bundleRelease
./gradlew clean assembleRelease
./gradlew clean :app:bundleProdRelease      # flavored: bundle<Flavor><BuildType>
./gradlew --no-daemon bundleRelease         # CI: no daemon
```

## Output paths

Relative to the application module (`app/` by default). `<variant>` is `release` for an unflavored
project, `prodRelease` for flavor `prod`.

| Artifact | Path |
|---|---|
| App bundle | `build/outputs/bundle/<variant>/app-<variant>.aab` |
| APK | `build/outputs/apk/<variant>/app-<variant>.apk` |
| R8 mapping | `build/outputs/mapping/<variant>/mapping.txt` |
| R8 missing rules | `build/outputs/mapping/<variant>/missing_rules.txt` |
| R8 seeds / usage / config | `build/outputs/mapping/<variant>/{seeds,usage,configuration}.txt` |
| Native debug symbols (APK path) | `build/outputs/native-debug-symbols/<variant>/native-debug-symbols.zip` |
| SDK-dependency metadata | `build/outputs/sdk-dependencies/<variant>/sdkDependency.txt` |

Do not hardcode these when the Android CLI is available — `android describe --project_dir=.` emits
JSON naming each build target's real output location, which survives module renames and custom
`applicationVariants` output naming.

## Size limits

- Total compressed download for a single install (base APK + config APKs): **4 GB**. Each on-demand
  feature module download is subject to the same 4 GB cap.
- The base module has a smaller compressed-download cap, commonly cited as **200 MB**, and asset
  packs have their own combined caps. Those numbers come from Play Console Help rather than
  developer.android.com — **re-check them against Play Console Help before treating a build as
  over or under the limit.**
- Measure before uploading, do not estimate: `bundletool get-size total` (see `verification.md`).

## R8 / minifyEnabled

```kotlin
buildTypes {
    getByName("release") {
        isMinifyEnabled = true     // R8: shrink, optimize, obfuscate
        isShrinkResources = true   // requires isMinifyEnabled
        proguardFiles(
            getDefaultProguardFile("proguard-android-optimize.txt"),
            "proguard-rules.pro",
        )
    }
}
```

`isMinifyEnabled = true` renames classes and methods. Every stack trace from that build is
unreadable without `mapping.txt`.

**Keep the mapping file, per versionCode, forever.**

- Upload it with the release — Play Console's release flow accepts a deobfuscation file, the
  Publishing API exposes `edits.deobfuscationfiles.upload`, `fastlane supply` takes `mapping:`, and
  the `r0adkll/upload-google-play` action takes `mappingFile:`. Without it, Android vitals and Play
  Console crash reports show obfuscated frames.
- Archive it in CI as a build artifact as well. A mapping file lost after the release is gone; the
  build is not reproducible byte-for-byte.
- Crash reporters need their own copy: Crashlytics uploads it via its Gradle plugin, Sentry via
  `sentry-android-gradle-plugin`. Play's copy does not feed them.
- One mapping file per versionCode. Never overwrite last release's.

When R8 breaks a release build that works in debug, start with
`build/outputs/mapping/<variant>/missing_rules.txt` — R8 writes the exact `-keep`/`-dontwarn` lines it
wants there. Paste them into `proguard-rules.pro`, then narrow them; a blanket
`-keep class ** { *; }` disables the shrinker you just enabled. See `troubleshooting.md`.

Reflection, JNI entry points, `Class.forName`, Gson/Moshi/kotlinx-serialization models, and anything
named in XML or a manifest need keep rules. Most libraries ship consumer rules; the ones that break
are usually your own reflective code.

## Native debug symbols

For projects with `.so` files (NDK, Flutter, React Native, any C/C++ dependency), stripped native
libraries produce unsymbolicated native crashes in Play Console.

```kotlin
buildTypes {
    getByName("release") {
        ndk { debugSymbolLevel = "FULL" }   // or "SYMBOL_TABLE"
    }
}
```

```groovy
buildTypes {
    release {
        ndk { debugSymbolLevel "FULL" }
    }
}
```

- `SYMBOL_TABLE` — function names. Enough to identify the crashing frame. Small.
- `FULL` — function names, files, and line numbers. Large (tens of MB); the AAB grows accordingly,
  but the symbols are metadata and are **not** delivered to devices.

For app bundles, AGP packages the symbols into the AAB and Play extracts them on upload. For the APK
path, AGP writes `build/outputs/native-debug-symbols/<variant>/native-debug-symbols.zip`, which is
uploaded separately (`debugSymbols:` in the upload action).

The exact packaging behaviour and the property's location moved between AGP versions — this is not
covered by the sources verified for this skill. Confirm against the AGP release notes for the
project's version, and confirm empirically by checking whether the built AAB contains a
`BUNDLE-METADATA/com.android.tools.build.debugsymbols/` entry:

```bash
unzip -l app/build/outputs/bundle/release/app-release.aab | grep -i debugsymbols
```

If the project has no `.so` files, skip this entirely — it does nothing for Java/Kotlin code.

## CI-specific flags

```bash
./gradlew --no-daemon --stacktrace bundleRelease
```

- `--no-daemon` — a daemon on an ephemeral runner is wasted memory and occasionally a stale-state bug.
- `--stacktrace` — turns an opaque failure into a diagnosable one. Not `--debug`, which buries the
  error in thousands of lines.
- Do **not** pass `--offline` unless dependencies are genuinely vendored.
- If the configuration cache errors on a signing or versioning hook, fix the hook rather than adding
  `--no-configuration-cache`; the usual cause is calling `System.getenv` or `exec` outside a
  `providers` API at configuration time.
