# signingConfigs

A `release` build type with no `signingConfig` does not fail. AGP signs it with the debug key or
leaves it unsigned, and the problem surfaces only when Play rejects the upload. Wire the config
explicitly and verify it before every release build.

## Where the credentials come from

Four sources, in descending order of preference.

| Source | Use for | Notes |
|---|---|---|
| Environment variables | CI | Nothing on disk, nothing in the process table. The default for automation. |
| `keystore.properties` at the repo root, gitignored | local developer machines | Google's documented shape. Never commit it. |
| `local.properties` | last resort locally | Already gitignored by the Android template, but it also holds `sdk.dir` — mixing machine config with secrets makes it easy to paste into an issue. |
| `-Pandroid.injected.signing.*` | one-off builds, no build-file edit | Values appear in the process table and in build scans. |

Never: a literal password in `build.gradle[.kts]`; a keystore inside the checkout; a
`System.getenv("X") ?: "fallback-password"` default; a CI step that echoes a secret.

## `keystore.properties`

At the repo root, gitignored:

```properties
storeFile=/Users/me/.android-keystores/myapp-upload.jks
storePassword=…
keyAlias=upload
keyPassword=…
```

Commit a `keystore.properties.example` with the keys and empty values so the shape is discoverable.

## Kotlin DSL — `app/build.gradle.kts`

Reads an environment variable first, then `keystore.properties`, and leaves the release build
unsigned when neither is present.

```kotlin
import java.util.Properties

val keystorePropertiesFile = rootProject.file("keystore.properties")
val keystoreProperties = Properties().apply {
    if (keystorePropertiesFile.exists()) {
        keystorePropertiesFile.inputStream().use { load(it) }
    }
}

fun credential(envName: String, propName: String): String? =
    System.getenv(envName) ?: keystoreProperties.getProperty(propName)

android {
    namespace = "com.example.myapp"
    compileSdk = 36

    signingConfigs {
        create("release") {
            val storePath = credential("ANDROID_KEYSTORE_PATH", "storeFile")
            if (storePath != null) {
                storeFile = file(storePath)
                storePassword = credential("ANDROID_KEYSTORE_PASSWORD", "storePassword")
                keyAlias = credential("ANDROID_KEY_ALIAS", "keyAlias")
                keyPassword = credential("ANDROID_KEY_PASSWORD", "keyPassword")
            }
            // Both signature schemes; v2 is what modern Android verifies.
            enableV1Signing = true
            enableV2Signing = true
        }
    }

    buildTypes {
        getByName("release") {
            // Null when no credentials were found. An unsigned artifact is a loud,
            // catchable failure; a debug-signed artifact is a silent one.
            signingConfig = signingConfigs.getByName("release").takeIf { it.storeFile != null }

            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
            ndk { debugSymbolLevel = "FULL" }
        }
    }
}
```

## Groovy — `app/build.gradle`

```groovy
def keystorePropertiesFile = rootProject.file("keystore.properties")
def keystoreProperties = new Properties()
if (keystorePropertiesFile.exists()) {
    keystorePropertiesFile.withInputStream { keystoreProperties.load(it) }
}

def credential = { String envName, String propName ->
    System.getenv(envName) ?: keystoreProperties[propName]
}

android {
    namespace "com.example.myapp"
    compileSdk 36

    signingConfigs {
        release {
            def storePath = credential("ANDROID_KEYSTORE_PATH", "storeFile")
            if (storePath != null) {
                storeFile      file(storePath)
                storePassword  credential("ANDROID_KEYSTORE_PASSWORD", "storePassword")
                keyAlias       credential("ANDROID_KEY_ALIAS", "keyAlias")
                keyPassword    credential("ANDROID_KEY_PASSWORD", "keyPassword")
            }
            enableV1Signing = true
            enableV2Signing = true
        }
    }

    buildTypes {
        release {
            signingConfig(signingConfigs.release.storeFile != null ? signingConfigs.release : null)

            minifyEnabled true
            shrinkResources true
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
            ndk { debugSymbolLevel "FULL" }
        }
    }
}
```

Google's own documented Groovy sample loads `keystore.properties` unconditionally with
`new FileInputStream(keystorePropertiesFile)` and assigns the config directly. That version throws
`FileNotFoundException` on any machine without the file — including every CI runner and every fresh
clone. The `exists()` guard above is the same config, made survivable.

## Environment variables in CI

```bash
export ANDROID_KEYSTORE_PATH="$RUNNER_TEMP/upload.jks"
export ANDROID_KEYSTORE_PASSWORD='…'
export ANDROID_KEY_ALIAS='upload'
export ANDROID_KEY_PASSWORD='…'
./gradlew --no-daemon bundleRelease
```

Names are arbitrary — they only have to match the build file. Keep them prefixed so they cannot
collide with anything else on the runner.

## Injected properties (no build-file change)

```bash
./gradlew bundleRelease \
  -Pandroid.injected.signing.store.file="$ANDROID_KEYSTORE_PATH" \
  -Pandroid.injected.signing.store.password="$ANDROID_KEYSTORE_PASSWORD" \
  -Pandroid.injected.signing.key.alias="$ANDROID_KEY_ALIAS" \
  -Pandroid.injected.signing.key.password="$ANDROID_KEY_PASSWORD"
```

This is what `fastlane`'s `gradle` action does under the hood. It is the right tool for signing a
build in a repository you do not want to modify, and the wrong tool for a permanent setup — the
values are visible to anything that can read the process table.

## Verify the wiring

```bash
./gradlew signingReport
```

Prints store path, alias, and SHA-1/SHA-256 per variant. Confirm the `release` variant shows the
upload keystore and not `~/.android/debug.keystore`.

Google's app-signing documentation describes reaching this report through Android Studio's Gradle
tool window (app → Tasks → android → signingReport) rather than the CLI. If the task is missing on a
given AGP version, confirm with `./gradlew tasks --all | grep -i signingreport` and fall back to
inspecting the built artifact per `verification.md`.

## Multiple keystores

Debug builds should keep using the auto-generated debug keystore — do not sign debug with the upload
key, and do not share one keystore across unrelated apps. If several apps share a keystore file, give
each its own alias and its own `keyPassword`.
