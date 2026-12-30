# Canonical Tech Stack

Single source of truth for coordinates and where to verify versions. **Every version below is `<<VERIFY_LATEST>>` by design** — resolve it against the listed source at generation time, never from memory.

<!-- Review date: <<STAMP_ON_VERIFY>> — update whenever versions are re-verified -->

| Library | Coordinate (group:artifact) | Version | Source of truth for latest |
| --- | --- | --- | --- |
| Kotlin (+ KMP plugin) | `org.jetbrains.kotlin.multiplatform` (plugin) | `<<VERIFY_LATEST>>` | https://github.com/JetBrains/kotlin/releases |
| kotlinx-coroutines | `org.jetbrains.kotlinx:kotlinx-coroutines-core` | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/org.jetbrains.kotlinx/kotlinx-coroutines-core |
| kotlinx-serialization | `org.jetbrains.kotlinx:kotlinx-serialization-json` (+ plugin `org.jetbrains.kotlin.plugin.serialization`, same version as Kotlin) | `<<VERIFY_LATEST>>` | https://github.com/Kotlin/kotlinx.serialization/releases |
| kotlinx-datetime | `org.jetbrains.kotlinx:kotlinx-datetime` | `<<VERIFY_LATEST>>` | https://github.com/Kotlin/kotlinx-datetime/releases |
| Ktor client | `io.ktor:ktor-client-core`, `-content-negotiation`, `-logging`, `io.ktor:ktor-serialization-kotlinx-json`; engines `io.ktor:ktor-client-okhttp` (android), `io.ktor:ktor-client-darwin` (ios) | `<<VERIFY_LATEST>>` | https://github.com/ktorio/ktor/releases |
| Koin | `io.insert-koin:koin-core`, `koin-android`, `koin-androidx-compose`, `koin-compose`, `koin-compose-viewmodel`, `koin-test` | `<<VERIFY_LATEST>>` | https://github.com/InsertKoinIO/koin/releases |
| SqlDelight | `app.cash.sqldelight:runtime`, `coroutines-extensions`, `android-driver`, `native-driver`; plugin `app.cash.sqldelight` | `<<VERIFY_LATEST>>` | https://github.com/sqldelight/sqldelight/releases |
| gitlive firebase-auth | `dev.gitlive:firebase-auth` | `<<VERIFY_LATEST>>` | https://github.com/GitLiveApp/firebase-kotlin-sdk/releases |
| gitlive firebase-firestore | `dev.gitlive:firebase-firestore` | `<<VERIFY_LATEST>>` | (same — keep ALL gitlive artifacts on ONE version) |
| gitlive firebase-functions | `dev.gitlive:firebase-functions` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-storage | `dev.gitlive:firebase-storage` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-messaging | `dev.gitlive:firebase-messaging` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-config | `dev.gitlive:firebase-config` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-common | `dev.gitlive:firebase-common` | `<<VERIFY_LATEST>>` | (same) |
| Firebase Android BOM | `com.google.firebase:firebase-bom` (androidMain/app module only) | `<<VERIFY_LATEST>>` | https://firebase.google.com/support/release-notes/android |
| SKIE | plugin `co.touchlab.skie` | `<<VERIFY_LATEST>>` | https://github.com/touchlab/SKIE/releases |
| BuildKonfig | plugin `com.codingfeline.buildkonfig` (+ `com.codingfeline.buildkonfig:buildkonfig-compiler` for `FieldSpec`) | `<<VERIFY_LATEST>>` | https://github.com/yshrsmz/BuildKonfig/releases |
| Compose Multiplatform | plugin `org.jetbrains.compose` (+ `org.jetbrains.kotlin.plugin.compose`, same version as Kotlin) | `<<VERIFY_LATEST>>` | https://github.com/JetBrains/compose-multiplatform/releases |
| Lifecycle ViewModel (KMP) | `org.jetbrains.androidx.lifecycle:lifecycle-viewmodel` (+ `lifecycle-viewmodel-compose` for Compose usage) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/org.jetbrains.androidx.lifecycle/lifecycle-viewmodel + https://github.com/JetBrains/compose-multiplatform/releases (ships with CMP releases) |
| DataStore Preferences (KMP) | `androidx.datastore:datastore-preferences-core` (commonMain-safe; `androidx.datastore:datastore-preferences` androidMain only) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/androidx.datastore/datastore-preferences-core |
| Navigation 3 (Compose-only; artifacts still evolving — verify names, not just versions) | `org.jetbrains.androidx.navigation3:*` (CMP) / `androidx.navigation3:navigation3-runtime`, `navigation3-ui` (Android) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/search?q=navigation3 + https://github.com/JetBrains/compose-multiplatform/releases |
| SQLiter (transitive of SqlDelight native driver; pin only on iOS linker issues) | `co.touchlab:sqliter-driver` | `<<VERIFY_LATEST>>` | https://github.com/touchlab/SQLiter/releases |
| Android Gradle Plugin | `com.android.library` / `com.android.application` | `<<VERIFY_LATEST>>` | https://developer.android.com/build/releases/gradle-plugin |

Maven Central search (any coordinate): `https://central.sonatype.com/search?q=<group>+<artifact>`

## Modern vs Legacy choices

Three templates offer an explicit A/B choice — modern (recommended for new projects) vs legacy (no-androidx-in-shared / match-existing-codebase). Pick per project, and pick consistently (Nav3 assumes ViewModel Option A):

| Concern | Modern (A) | Legacy (B) | Template |
| --- | --- | --- | --- |
| ViewModel | `androidx.lifecycle.ViewModel` in commonMain (`org.jetbrains.androidx.lifecycle:lifecycle-viewmodel`) | Custom `BaseViewModel` expect/actual | `templates/viewmodel.kt.md` |
| SessionManager storage | One common impl on multiplatform DataStore (`datastore-preferences-core`) | Per-platform impls (Android DataStore + iOS NSUserDefaults) | `templates/session-manager.kt.md` |
| Navigation | Navigation 3 (shared Compose UI only) | Sealed `Screen` routes + SwiftUI state switch | `templates/navigation.kt.md` |

## Swift Export watch

JetBrains **Swift Export** is still experimental as of mid-2026: no `Flow` support, and it is mutually exclusive with the Obj-C export that SKIE plugs into — you cannot run both. **SKIE remains the production choice** for Swift interop (sealed → enums, Flow → AsyncSequence, suspend → async). Re-evaluate only when JetBrains declares Swift Export stable AND it covers Flow; until then, do not emit Swift Export config in generated projects.

## Version-check policy

Matches the SKILL.md **Version Resilience Protocol**:

1. **Verify before emitting.** Every version token stays `<<VERIFY_LATEST>>` until checked against the source URL above (WebFetch/WebSearch at generation time).
2. **`gradle/libs.versions.toml` always.** Never inline versions in `build.gradle.kts`.
3. **Prefer BOMs** where they exist (Firebase Android BOM, Compose BOM, Ktor BOM) — one verified version pins the family.
4. **KMP-compat check:** before adding any commonMain dependency, confirm Maven Central lists a `-iosarm64` (and `-iossimulatorarm64`) variant. No iOS variant → androidMain only.
5. **Stamp snippets:** `// Verified <YYYY-MM-DD> via <source-url>` above every emitted dependency block; update this file's review-date comment at the same time.
6. **Lockstep families:** all `dev.gitlive:firebase-*` artifacts share one version ref; `org.jetbrains.kotlin.plugin.serialization` and `...plugin.compose` track the Kotlin version exactly.
7. **Cross-version compatibility (see matrix below):** latest-stable of each library independently is NOT enough — the versions must be compatible with *each other*. Verify every pair before emitting a version set.

## Cross-Version Compatibility Matrix

"Each lib at latest stable" can still produce a broken build (CMP compiled against an older Kotlin, SKIE lagging a Kotlin release, AGP too old for the Gradle in the wrapper). Before finalizing `libs.versions.toml`, verify these pairs against the OFFICIAL matrices:

| Pair | Rule | Official source |
|---|---|---|
| Kotlin ↔ Compose Multiplatform | CMP release notes name the exact supported Kotlin version(s) — if the newest Kotlin isn't listed yet, hold Kotlin back | https://www.jetbrains.com/help/kotlin-multiplatform-dev/compatibility-guide.html + CMP release notes |
| Kotlin ↔ SKIE | SKIE binds to Kotlin compiler internals; its release notes list supported Kotlin versions — SKIE lags new Kotlin releases by days-to-weeks, hold Kotlin back until supported | https://github.com/touchlab/SKIE/releases |
| Kotlin ↔ KSP ↔ Room (Room-KMP projects) | KSP version is prefixed with the exact Kotlin version (`<kotlin>-<ksp>`); mismatched prefix = broken codegen | https://github.com/google/ksp/releases |
| AGP ↔ Gradle | Each AGP release requires a minimum Gradle; check before bumping either | https://developer.android.com/build/releases/gradle-plugin#updating-gradle |
| AGP ↔ compileSdk/targetSdk | targetSdk per current Play policy; Play flags outdated AGP in the App Bundle R8 report ("upgrade AGP" hint) | https://developer.android.com/google/play/requirements/target-sdk |
| Kotlin ↔ kotlinx libs | coroutines/serialization/datetime declare their minimum Kotlin in release notes; usually forgiving, still confirm on major Kotlin bumps | each repo's releases page |

Resolution order when versions conflict: pick **Kotlin** first (newest version supported by BOTH Compose Multiplatform and SKIE), then let plugin-lockstep artifacts follow it, then everything else at latest stable that passes the KMP-compat check.

`scripts/check-versions.sh` verifies latest-stable + iOS-target existence per artifact; the pairwise matrix above is what the assistant must verify with WebFetch at generation time (sources are stable URLs).

## Gradle snippets

**SKIE plugin** (`shared/build.gradle.kts` — better Swift interop: sealed classes → Swift enums, Flow → AsyncSequence, suspend → async):
```kotlin
plugins {
    alias(libs.plugins.kotlinMultiplatform)
    alias(libs.plugins.androidLibrary)
    alias(libs.plugins.sqldelight)
    alias(libs.plugins.kotlinxSerialization)
    id("co.touchlab.skie") version "<<VERIFY_LATEST>>"
    id("com.codingfeline.buildkonfig") version "<<VERIFY_LATEST>>"
}
```

**BuildKonfig** — loads `local.properties` (gitignored) into generated `BuildKonfig.<FIELD>` constants. **Non-secret config only** (cloud names, publishable keys, presets, flags) — values are extractable from the binary; true secrets belong in Cloud Functions Secret Manager (see `templates/api-client.kt.md`):
```kotlin
import com.codingfeline.buildkonfig.compiler.FieldSpec
import java.util.Properties

val localProperties = Properties()
val localPropertiesFile = rootProject.file("local.properties")
if (localPropertiesFile.exists()) {
    localProperties.load(localPropertiesFile.inputStream())
}

buildkonfig {
    packageName = "<pkg>"
    defaultConfigs {
        buildConfigField(FieldSpec.Type.STRING, "CDN_CLOUD_NAME",
            localProperties.getProperty("cdn.cloudName", ""))
        buildConfigField(FieldSpec.Type.STRING, "CDN_UPLOAD_PRESET",
            localProperties.getProperty("cdn.uploadPreset", ""))
        buildConfigField(FieldSpec.Type.STRING, "PUBLIC_API_BASE_URL",
            localProperties.getProperty("api.baseUrl", ""))
        buildConfigField(FieldSpec.Type.STRING, "FEATURE_X_ENABLED", "false")
    }
}
```

Backend (Firebase Functions) versions — `firebase-functions`, `firebase-admin`, `zod`, `typescript`, `vitest`, Node engine — are all `<<VERIFY_LATEST>>` against the npm registry (`https://www.npmjs.com/package/<name>`); see `templates/backend/firebase-functions.md`.
