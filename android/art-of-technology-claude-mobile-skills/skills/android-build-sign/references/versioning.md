# Versioning

Both values live in `defaultConfig` in the application module's build file and are merged into the
manifest by AGP. Do not also declare `android:versionCode`/`android:versionName` in
`AndroidManifest.xml` — the Gradle values win and the duplicate drifts.

| Field | Type | Who sees it | What Play does with it |
|---|---|---|---|
| `versionCode` | positive integer | nobody — internal only | Orders releases. Rejects an upload whose code was already used for this package. |
| `versionName` | string | users, in the store listing and Settings | Displayed. Carries no ordering meaning. |

## Why versionCode must increase

Play treats `versionCode` as the identity of a build for a package name. On upload it rejects any
code that has been used before — **on any track, including internal testing, and including releases
that were later deleted, halted, or rolled back**. A burned code stays burned for the life of the
app. Android also uses it to decide whether an installed app is older than an available one, so a
code that goes backwards produces an app users cannot update to.

Practical consequences:

- Bump the code for *every* upload, not every user-visible release. A rejected upload still consumed
  its code.
- Never reuse a code after a rollback; go up.
- Keep the sequence monotonic across tracks. Internal, closed, open, and production share one number
  space.
- Google Play caps `versionCode` at a documented maximum (commonly cited as `2100000000`). Re-check
  the current cap against Play Console Help before adopting a scheme that grows fast — a
  timestamp-derived code can approach it.

## Driving versionCode from CI

Pick one scheme and never mix them; switching schemes mid-life can produce a lower number than an
existing upload.

| Scheme | Value | Trade-off |
|---|---|---|
| CI run number | `${{ github.run_number }}` | Simple, always increases. Resets if the workflow file is renamed or recreated — offset it (`run_number + 10000`) if that risk is real. |
| Git commit count | `git rev-list --count HEAD` | Reproducible from a checkout. Needs a full clone (`fetch-depth: 0`), and can collide across branches. |
| Timestamp | `date -u +%y%m%d%H` | Never collides. Grows toward the cap and is not reproducible. |
| Play's current max + 1 | Publishing API `edits.tracks.get` | Authoritative, cannot collide. Needs a service account and a network call at build time. |

The CI run number is the default recommendation: it is one line, it monotonically increases, and it
never needs the network.

### Kotlin DSL

```kotlin
// app/build.gradle.kts
fun releaseVersionCode(): Int {
    // CI supplies -PversionCode=… or the ORG_GRADLE_PROJECT_versionCode env var.
    providers.gradleProperty("versionCode").orNull?.let { return it.trim().toInt() }
    // Local fallback: commit count. Requires a full clone.
    val commits = providers.exec {
        commandLine("git", "rev-list", "--count", "HEAD")
    }.standardOutput.asText.get().trim()
    return commits.toInt()
}

android {
    defaultConfig {
        applicationId = "com.example.myapp"
        minSdk = 24
        targetSdk = 36
        versionCode = releaseVersionCode()
        versionName = "3.7.0"
    }
}
```

`providers.exec { }` is Gradle 7.5+ and is configuration-cache safe. On older Gradle, use a
`ByteArrayOutputStream` with `exec { }` and accept that it breaks the configuration cache — or drop
the git fallback and require `-PversionCode`.

### Groovy

```groovy
// app/build.gradle
def releaseVersionCode() {
    def fromProperty = providers.gradleProperty("versionCode").getOrNull()
    if (fromProperty != null) {
        return fromProperty.trim() as int
    }
    def commits = providers.exec {
        commandLine "git", "rev-list", "--count", "HEAD"
    }.standardOutput.asText.get().trim()
    return commits as int
}

android {
    defaultConfig {
        applicationId "com.example.myapp"
        minSdk 24
        targetSdk 36
        versionCode releaseVersionCode()
        versionName "3.7.0"
    }
}
```

### Supplying it

```bash
./gradlew bundleRelease -PversionCode=412
# or, without touching the command line:
ORG_GRADLE_PROJECT_versionCode=412 ./gradlew bundleRelease
```

## versionName

Keep it in one place so it cannot disagree with a tag or a changelog. Either read it from
`gradle.properties`:

```properties
# gradle.properties
appVersionName=3.7.0
```

```kotlin
versionName = providers.gradleProperty("appVersionName").get()
```

…or derive it from the release tag in CI (`-PappVersionName=${GITHUB_REF_NAME#v}`). Do not hand-edit
it in two files.

## ABI splits

If the project emits per-ABI APKs (`splits { abi { … } }`), each split needs its own unique
`versionCode`. The conventional pattern offsets a base code by an ABI index:

```kotlin
val abiCodes = mapOf("armeabi-v7a" to 1, "arm64-v8a" to 2, "x86" to 3, "x86_64" to 4)

androidComponents.onVariants { variant ->
    variant.outputs.forEach { output ->
        val abi = output.filters.find { it.filterType.name == "ABI" }?.identifier
        val offset = abiCodes[abi] ?: 0
        output.versionCode.set((output.versionCode.orNull ?: 0) + offset * 1_000_000)
    }
}
```

This does not apply to app bundles — an AAB carries one `versionCode` and Play generates the splits.
Prefer the bundle.

## Checking what is already uploaded

Play Console → Release → the track → **App bundle explorer** lists every version code ever uploaded.
If a build is being prepared without Console access, ask for the highest existing code rather than
guessing; a guess that is too low costs a full rebuild.
