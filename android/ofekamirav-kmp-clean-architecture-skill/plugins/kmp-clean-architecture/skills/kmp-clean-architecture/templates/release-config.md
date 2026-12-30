# Android Release Build — R8 & Play Console Optimization

Prevents the Play Console "App optimization: **Low**" warning (missing optimization/obfuscation/shrinking scores, "upgrade AGP for R8 repackaging" hint). Generate this configuration for every new project — a release build without it ships unminified and scores Low.

## composeApp/build.gradle.kts

```kotlin
android {
    buildTypes {
        release {
            isMinifyEnabled = true          // R8 code shrinking + obfuscation
            isShrinkResources = true        // resource shrinking
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }
}
```

Rules:
- `proguard-android-optimize.txt` (not the plain variant) — enables R8 optimization passes.
- R8 **full mode** is the default since AGP 8 — do not set `android.enableR8.fullMode=false`.
- AGP `<<VERIFY_LATEST>>` — Play Console's "class repackaging" R8 line requires AGP 9+; staying current is what keeps all four R8 checkmarks green.
- 16 KB page size support: AGP 8.5.1+ packages native libs correctly by default. KMP native frameworks and current NDK-based deps (SqlDelight native driver etc.) are compliant at current versions — surfaced as a green "16KB supported" row in Play Console.

## composeApp/proguard-rules.pro

```proguard
# --- kotlinx-serialization (reflection-free but needs serializer retention) ---
-keepattributes *Annotation*, InnerClasses
-keep,includedescriptorclasses class **$$serializer { *; }
-keepclassmembers class * { *** Companion; }
-keepclasseswithmembers class * { kotlinx.serialization.KSerializer serializer(...); }

# --- Ktor (OkHttp engine) ---
-dontwarn okhttp3.**
-dontwarn org.slf4j.**

# --- Koin: constructor-injected classes resolved reflectively on Android ---
-keepclassmembers class * extends androidx.lifecycle.ViewModel { <init>(...); }
```

- DTOs need no blanket `-keep` — the serializer rules above cover `@Serializable` classes; do NOT add `-keep class <pkg>.** { *; }` (defeats the whole point, and Play scores drop back to Low).
- Firebase (gitlive wraps the Android SDK) and SqlDelight ship consumer rules — no manual rules needed at current versions; only add rules on actual R8 `Missing class` output.
- `shared` module: put library-specific keeps in `shared/consumer-rules.pro` (`consumerProguardFiles("consumer-rules.pro")` in the shared android block) so every consuming app inherits them.

## Verification (release checklist)

1. `./gradlew :composeApp:bundleRelease` — must succeed with R8 (fix `Missing class` warnings via targeted `-keep`/`-dontwarn`, never blanket keeps).
2. Install the release build and smoke-test: serialization round-trip (login/fetch), Firestore listeners, deep links — reflection-adjacent paths break first under R8.
3. After upload, Play Console → App Bundle Explorer → the optimization panel must show: optimization/obfuscation/shrinking **scores present** (not "-"), all R8 settings checked, 16 KB supported. "Low" = minify off or AGP outdated — fix before rollout.
