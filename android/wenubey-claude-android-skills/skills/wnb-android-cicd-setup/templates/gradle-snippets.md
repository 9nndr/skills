# Gradle snippets for the release pipeline

Replace `<module>` with the application module (usually `app`).

## gradle/libs.versions.toml

```toml
[versions]
# 3.x supports AGP 8. GPP 4.x requires AGP 9 — use the 4.x line only after moving to AGP 9.
gradlePlayPublisher = "3.13.0"

[plugins]
play-publisher = { id = "com.github.triplet.play", version.ref = "gradlePlayPublisher" }
```

## build.gradle.kts (root)

```kotlin
plugins {
    // …existing aliases…
    alias(libs.plugins.play.publisher) apply false
}
```

## <module>/build.gradle.kts

```kotlin
import com.android.build.api.dsl.ManagedVirtualDevice
import com.github.triplet.gradle.androidpublisher.ReleaseStatus
import java.util.Properties

plugins {
    // …existing aliases…
    alias(libs.plugins.play.publisher)
}

// The upload key lives outside the repo; keystore.properties (gitignored) points at it.
// Without that file the release build is simply left unsigned, so a fresh clone still builds.
val keystorePropertiesFile = rootProject.file("keystore.properties")
val keystoreProperties = Properties().apply {
    if (keystorePropertiesFile.exists()) keystorePropertiesFile.inputStream().use(::load)
}

// Release versions come from the git tag: CI passes -PversionName=1.2.3 for tag v1.2.3.
// versionCode is derived from it (1.2.3 → 10203), so every tag gets a unique, increasing code.
val appVersionName: String = providers.gradleProperty("versionName").orNull ?: "1.0.0"
val appVersionCode: Int = appVersionName.let { name ->
    val parts = requireNotNull(Regex("""(\d+)\.(\d+)\.(\d+)""").matchEntire(name)) {
        "versionName must look like 1.2.3, was '$name'"
    }.destructured.toList().map(String::toInt)
    val (major, minor, patch) = parts
    require(minor < 100 && patch < 100) { "minor and patch must be below 100, was '$name'" }
    major * 10_000 + minor * 100 + patch
}

android {
    defaultConfig {
        versionCode = appVersionCode
        versionName = appVersionName
    }

    signingConfigs {
        if (keystorePropertiesFile.exists()) {
            create("release") {
                storeFile = file(keystoreProperties.getProperty("storeFile"))
                storePassword = keystoreProperties.getProperty("storePassword")
                keyAlias = keystoreProperties.getProperty("keyAlias")
                keyPassword = keystoreProperties.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.findByName("release")
        }
    }

    testOptions {
        // An emulator Gradle downloads, boots and tears down itself, so CI can run the UI tests
        // with one task: ./gradlew pixel6Api34DebugAndroidTest. ATD images are slimmed for testing.
        managedDevices {
            allDevices {
                create<ManagedVirtualDevice>("pixel6Api34") {
                    device = "Pixel 6"
                    apiLevel = 34
                    systemImageSource = "aosp-atd"
                }
            }
        }
    }
}

// Gradle Play Publisher. Credentials come from the ANDROID_PUBLISHER_CREDENTIALS environment
// variable (a GitHub secret on CI), so no key file is ever referenced from the build.
play {
    track.set("internal")
    defaultToAppBundles.set(true)
    releaseStatus.set(ReleaseStatus.COMPLETED)
}
```

## .gitignore

```gitignore
# Release signing — never commit the upload key or its passwords
keystore.properties
*.jks
*.keystore
# Google service-account keys must never land in the repo root
/*.json
```
