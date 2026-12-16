# Project setup

A single-module app (`:app`) is enough for most apps up to tens of thousands of lines. Split modules only when build
times hurt.

## Decide before writing code

- **Package name** (`applicationId`): permanent on Google Play and registered in Firebase. Pick it first.
- **minSdk**: 26 (Android 8.0) covers nearly all active devices and gives `java.time` without desugaring. Note what
  you lose below each API level you support (see `notifications-and-alarms.md`, `security-and-privacy.md`).
- **compileSdk / targetSdk**: the newest stable. Google Play requires new apps and updates to target a recent level
  each year; check the current deadline in Play Console before release.
- **Languages** of the UI from day one: retrofitting string resources is far more work than starting with them.

## Files

`settings.gradle.kts`:

```kotlin
pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "MyApp"
include(":app")
```

Root `build.gradle.kts` only declares plugins (`apply false`). With AGP 9 the Android plugin compiles Kotlin itself;
keep the Kotlin plugin entry only to pin the Kotlin version used by the Compose and serialization plugins.

`gradle/libs.versions.toml` holds every version in one place. Example shape (versions are examples from late 2026):

```toml
[versions]
agp = "9.5.1"
kotlin = "2.4.21"
ksp = "2.3.14"
composeBom = "2026.09.00"
room = "2.8.5"
lifecycle = "2.11.0"
navigationCompose = "2.10.2"
coroutines = "1.11.0"
firebaseBom = "35.2.0"
billing = "9.1.0"
glance = "1.2.0"
robolectric = "4.18"

[libraries]
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-compose-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }
# ...

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
kotlin-compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
room = { id = "androidx.room", version.ref = "room" }
```

`app/build.gradle.kts` essentials:

```kotlin
room { schemaDirectory("$projectDir/schemas") }   // commit app/schemas/: migrations are tested against it

android {
    namespace = "com.example.myapp"
    compileSdk = 37
    defaultConfig {
        applicationId = "com.example.myapp"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0"
        // Machine-specific or secret-ish config comes from local.properties (git-ignored), never from source.
        val local = Properties().apply {
            rootProject.file("local.properties").takeIf { it.exists() }?.inputStream()?.use { load(it) }
        }
        buildConfigField("String", "API_BASE_URL", "\"${local.getProperty("myapp.apiBaseUrl", "")}\"")
        // Manifest values can come from the same place, e.g. the App Link host.
        manifestPlaceholders["linkHost"] = local.getProperty("myapp.linkHost", "localhost")
    }
    buildTypes {
        release {
            isMinifyEnabled = true        // on from day one: R8 bugs are cheaper found early
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { compose = true; buildConfig = true }
    androidResources { generateLocaleConfig = true }      // per-app language setting on Android 13+
    testOptions { unitTests.isIncludeAndroidResources = true }   // Robolectric needs resources
}
```

An empty `API_BASE_URL` is a useful switch: the debug build can fall back to a fake service so the app runs without
a backend.

## Pinning a vulnerable transitive dependency

When a scanner flags a library you do not depend on directly (e.g. Guava pulled in by Firestore's gRPC), raise it with
a constraint instead of adding a direct dependency:

```kotlin
dependencies {
    constraints {
        implementation(libs.guava) { because("GHSA-xxxx: fixed in 33.7.2") }
    }
}
```

Check it took effect:

```bash
./gradlew :app:dependencyInsight --configuration releaseRuntimeClasspath --dependency com.google.guava:guava
# expect "Selection reasons: By constraint"
```

## .gitignore

```
.gradle/
.kotlin/
build/
/local.properties
.idea/
*.iml
/captures
/app/google-services.json     # project ids and a restricted API key; keep it out of public repos
```

Keystores (`*.jks`, `*.keystore`) and any `.env` / `.dev.vars` file belong outside the repo or in `.gitignore`.

## Toolchain

- Use the JDK bundled with Android Studio (`<Android Studio>/jbr`) as `JAVA_HOME` for command-line Gradle; system
  JDKs of other versions cause confusing errors.
- `scripts/find_sdk.sh` prints the SDK, `adb`, build-tools and JDK it finds.
- Run Gradle with `-q` and filter the output; read the full log only when something fails.

## Removing the sample Items feature

The starter's example feature is a template, not something to keep. Delete in one pass: `domain/Item.kt`,
`data/ItemDao.kt`, `ItemEntity.kt`, `ItemRepository.kt`, the `ui/items/` folder, their tests, and
`app/schemas/.../AppDatabase/1.json`; then replace the `entities` list and the DAO accessor in `AppDatabase`, the
repository in `AppContainer`, the routes in `AppNavHost` and the `items_*`/`edit_*` strings in every language. The
database stays at version 1 while the app is unreleased; the schema file regenerates on the next build. Nothing
compiles until all of those are done, so do the removal in one go and build once.
