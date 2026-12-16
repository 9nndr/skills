# Performance and stability

Fast start, smooth scrolling, no ANRs, and knowing when the app crashes on someone else's phone. Measure on a
**release** build: debug builds are several times slower and say nothing about real performance
(`release-build-and-r8.md`).

## Startup

- `Application.onCreate` runs before the first frame, on every process start, including starts for a broadcast,
  a widget update or a worker. Keep it to creating the container; everything inside is `lazy`
  (`architecture-and-data.md`). Opening the database, initializing SDKs and scheduling work there slows every start.
- Libraries that initialize themselves through a `ContentProvider` add up. Check the merged manifest
  (`app/build/intermediates/merged_manifests/`) and use App Startup (`androidx.startup`) to make them lazy or
  ordered.
- Show the first screen from local data (Room, DataStore) and refresh from the network after. Use the SplashScreen
  API (`installSplashScreen()`) and keep it only while the very first state loads.
- Measure cold start with `am start -W` (`release-build-and-r8.md`), median of several runs, and record it per
  release.

## Baseline Profiles

A Baseline Profile lists the classes and methods used during start-up and common journeys; the Play Store and
`profileinstaller` compile them ahead of time on install, so the first runs are not interpreted. Google reports
around 30% faster first launch; Compose apps gain most, because Compose ships as a library and is not precompiled by
the system.

1. Add a module with Android Studio's "Baseline Profile Generator" template, or by hand: a `com.android.test` module
   with the `androidx.baselineprofile` plugin, and the same plugin plus
   `implementation("androidx.profileinstaller:profileinstaller")` in `:app`.
2. Write the generator as a test that walks the critical journey:

   ```kotlin
   @RunWith(AndroidJUnit4::class)
   class BaselineProfileGenerator {
       @get:Rule val rule = BaselineProfileRule()

       @Test fun generate() = rule.collect(packageName = "com.example.app") {
           pressHome()
           startActivityAndWait()
           device.findObject(By.text("Today")).click()      // walk what users do first
           device.waitForIdle()
       }
   }
   ```

3. Generate on an emulator or a Gradle managed device (`ci.md`): `./gradlew :app:generateBaselineProfile`. The
   result lands in `app/src/release/generated/baselineProfiles/` and is packaged into the release build. Commit it and
   regenerate when the start-up path changes.
4. Prove it with Macrobenchmark: a `StartupBenchmark` using `StartupTimingMetric` with
   `CompilationMode.None()` against `CompilationMode.Partial()`. Report both medians.

The generator installs and drives the app: run it on an emulator only, never on the user's phone (Hard rule 2).

## Smooth UI (jank)

- Turn on "Profile HWUI rendering" or use Android Studio's profiler on a release build; a few janky frames on a debug
  build mean nothing.
- Read state as late as possible. A scroll offset or an animated value read in the composition recomposes the whole
  screen every frame; read it in a lambda modifier (`Modifier.offset { ... }`, `graphicsLayer { ... }`,
  `drawBehind { ... }`) so only layout or drawing runs.
- `derivedStateOf` for values computed from frequently changing state ("show the scroll-to-top button" from the
  scroll position), so recomposition happens when the result changes, not on every pixel.
- Stable keys in lazy lists (`compose-ui.md`). Do not sort, filter or format big lists inside a composable; do it in
  the ViewModel or the Repository and pass the result.
- Strong skipping is on by default in current Kotlin Compose compilers; unstable parameters (a plain `List` from
  another module) can still cause extra recompositions. Check with the compiler's stability reports before adding
  `@Immutable` annotations everywhere.

## ANRs

An ANR (Application Not Responding) is the main thread blocked for about 5 seconds during input, or a broadcast
receiver taking more than about 10 seconds. Play counts ANRs in Android vitals next to crashes, and high rates lower
store visibility.

- No disk or network on the main thread. Enable StrictMode in debug builds to catch it while developing:

  ```kotlin
  if (BuildConfig.DEBUG) StrictMode.setThreadPolicy(
      StrictMode.ThreadPolicy.Builder().detectDiskReads().detectDiskWrites().detectNetwork().penaltyLog().build()
  )
  ```

- `SharedPreferences.apply()` can block `onPause` while it flushes; move settings to DataStore
  (`architecture-and-data.md`).
- Broadcast receivers: `goAsync()` and finish quickly, or hand the work to WorkManager
  (`notifications-and-alarms.md`). Never `runBlocking` in `onReceive`.
- `runBlocking` on the main thread is an ANR waiting to happen, including in `Application.onCreate` and in
  `Activity.onCreate`.

## Memory

- LeakCanary in debug builds only (`debugImplementation`) reports leaked activities and ViewModels with the reference
  chain. Common causes: a `Context` or `View` kept in a singleton or in the container, a listener never
  unregistered, a coroutine in a process scope that captures an activity.
- Large bitmaps: let the image loader resize to the view size (`networking.md`, Images).

## Crash reporting

Play Console shows crashes and ANRs from users who share diagnostics, a day or more late and without custom
context. For faster and fuller reports add a crash reporter. Firebase Crashlytics is the common choice when the app
already uses Firebase; Sentry is an alternative that also covers the backend.

```kotlin
// app/build.gradle.kts
plugins { alias(libs.plugins.firebase.crashlytics) }     // uploads the R8 mapping file on release builds
dependencies { implementation("com.google.firebase:firebase-crashlytics") }   // version from the Firebase BoM
```

- **Mapping files**: with R8 on, stack traces are obfuscated. The Crashlytics Gradle plugin uploads `mapping.txt`
  during `assembleRelease`/`bundleRelease`; Play Console needs the same file for its own reports (uploaded with the
  App Bundle). Keep `-keepattributes SourceFile,LineNumberTable` for line numbers (`release-build-and-r8.md`).
- **Turn it off in debug builds** so development crashes do not pollute the dashboard:
  `buildTypes { debug { configure<CrashlyticsExtension> { mappingFileUploadEnabled = false } } }` and
  `Firebase.crashlytics.isCrashlyticsCollectionEnabled = !BuildConfig.DEBUG` at start.
- **Non-fatals for caught errors that matter**: `Firebase.crashlytics.recordException(e)` where you swallow an
  exception that means a bug (a failed migration, an unexpected server response). Not for expected network failures.
- **No personal data** in custom keys, logs or user ids: use a random install id, not an email or name. Crash
  reports are personal data under GDPR when they can identify a user; declare them in the data safety form and the
  privacy policy (`security-and-privacy.md`, `play-store-launch.md`). Where consent is required, start collection
  only after the user agrees: set the manifest `<meta-data>` `firebase_crashlytics_collection_enabled` to `false`,
  then call `Firebase.crashlytics.isCrashlyticsCollectionEnabled = true` after consent.
- Test once on a release build on an emulator: throw a test exception from a debug-only menu or a temporary button,
  restart the app (reports are sent on the next launch), and check the dashboard shows a readable stack trace.

## Measure, then fix

Record per release: APK or AAB size, cold start median, crash-free users and ANR rate from Play vitals. A change
that makes one of them worse should be a conscious decision, not a surprise.
