# Testing

## What to test where

| Layer | Tool | Notes |
| --- | --- | --- |
| Rules in `domain/` | JUnit, plain JVM | The bulk of tests. Fast. Pass dates and times in. |
| Repository, DAOs, migrations | Robolectric + in-memory Room | Real SQLite, no emulator |
| Android glue (notifications, receivers) | Robolectric where possible | Shadows cover a lot; verify on a device anyway |
| Screen behaviour (state in, clicks out) | Compose UI test on Robolectric | Fast, runs with unit tests; see below |
| Key flows across screens, real rendering | Compose UI test as an instrumented test on an emulator | Slower; keep few |
| Screens and flows by eye | Emulator walk-through with screenshots | See `device-testing.md` |
| Server | `node --test` (or the platform's runner) with fakes for Google, the model and the database | Run the real worker locally for concurrency tests |

## Robolectric setup

```kotlin
@RunWith(RobolectricTestRunner::class)
// A plain Application: the real one's onCreate would open the production database and schedule alarms.
@Config(sdk = [35], application = android.app.Application::class)
class RepositoryTest {
    private lateinit var db: AppDatabase
    private lateinit var repo: Repository

    @Before fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java)
            .allowMainThreadQueries()
            .build()
        repo = Repository(db, now = { 1_000L }, today = { LocalDate.of(2026, 11, 16) })
    }
    @After fun tearDown() = db.close()
}
```

- `testOptions { unitTests.isIncludeAndroidResources = true }` so string and resource lookups work.
- Pin `sdk` to a level Robolectric supports; it lags behind the newest Android.
- Robolectric warnings about `System::load` / native access on new JDKs are noise.

## Compose UI tests

Test a screen by giving it state and checking what it shows and what it calls back. Screens that take state and
lambdas (not a ViewModel) are easy to test this way (`compose-ui.md`).

```kotlin
// app/build.gradle.kts
dependencies {
    testImplementation(platform(libs.androidx.compose.bom))
    testImplementation("androidx.compose.ui:ui-test-junit4")        // Robolectric runs
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")  // emulator runs
    debugImplementation("androidx.compose.ui:ui-test-manifest")      // provides the empty activity the rule launches
}
```

```kotlin
@RunWith(RobolectricTestRunner::class)          // remove for an instrumented test in src/androidTest
@Config(sdk = [35], application = android.app.Application::class)
class EditItemScreenTest {
    @get:Rule val compose = createComposeRule()

    @Test fun saveIsDisabledUntilNameIsEntered() {
        var saved: String? = null
        compose.setContent {
            AppTheme { EditItemScreen(state = EditState(name = ""), onSave = { saved = it }) }
        }
        compose.onNodeWithText("Save").assertIsNotEnabled()
        compose.onNodeWithText("Name").performTextInput("Walk")
        compose.onNodeWithText("Save").assertIsEnabled().performClick()
        assertEquals("Walk", saved)
    }
}
```

- Find nodes the way a user does: by text or content description. Use `Modifier.testTag` only for things without
  either (a chart, an empty container), and read the text from resources
  (`context.getString(R.string.save)`) in localized apps so the test does not break when the wording changes.
- `onNodeWithText` fails if more than one node matches; use `onAllNodesWithText(...)[0]` or narrow with
  `hasAnyAncestor(...)`.
- Compose waits for idle between actions. Work outside Compose (a real `Dispatchers.IO` call, Room's invalidation)
  is invisible to it: use `compose.waitUntil(timeoutMillis = 5_000) { ... }` instead of `Thread.sleep`.
- An infinite animation (a spinner, a pulsing badge) keeps Compose from ever going idle and the test times out. Set
  `compose.mainClock.autoAdvance = false` and advance by hand, or hide the animation behind a parameter.
- Instrumented tests go in `src/androidTest`, need `testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"`
  in `defaultConfig`, and run with `./gradlew :app:connectedDebugAndroidTest` against **every connected device**. The
  run installs the app and the test APK and uninstalls both afterwards, which deletes the app's data. With the user's
  phone attached, set `ANDROID_SERIAL=emulator-5554` first so only the emulator is used, or unplug the phone. In CI
  use Gradle managed devices (`ci.md`).
- Turn off animations on the test emulator (`adb -s <serial> shell settings put global animator_duration_scale 0`,
  same for `transition_animation_scale` and `window_animation_scale`). Emulator only: never change settings on the
  user's phone.

## Coroutines in tests

- `runTest` uses virtual time: `delay` and `withTimeout` jump instantly when nothing else runs. That is great for pure
  coroutine code and wrong when the code under test waits on real threads (Room's invalidation, `Dispatchers.IO`):
  a `withTimeout` can fire before real work finishes. Use `runBlocking` with a real timeout for those tests.
- A `shareIn`/`stateIn` started in a scope you create must be cancelled at the end (`try { ... } finally {
  scope.cancel() }`), or the test leaks a running collector.
- A ViewModel that runs a ticker (`while (isActive) { delay(250); tick() }`, a countdown, a poll) never lets
  `runTest` go idle: `runTest` keeps advancing virtual time until nothing is scheduled, so a test that leaves the
  loop running hangs forever and the Gradle test executor stays alive. End the loop inside the test (finish or give up
  the session) before the last line, and cap a run with `timeout 200 ./gradlew ...`. If a run hangs, kill the leftover
  `Gradle Test Executor` java process before the next one.
- Drive "time passes" with a pinned clock you advance by hand (`clock += 11_000`) plus `advanceTimeBy(500)` and
  `runCurrent()`; do not wait for real time.
- To test a shared flow, collect it from two coroutines, write, and assert both see the new value with
  `first { predicate }` inside `withTimeout`.

## Statistical or random behaviour

Seed every random generator from inputs (for example a hash of user id and item id) so the same input always gives
the same result. For probability tables, simulate many draws (100,000) and assert each rate is within a tolerance
(e.g. 0.5 percentage points). For detectors that look for patterns in user data, test on random data with no
pattern and measure the false-positive rate before trusting any threshold.

## Running and reading results

```bash
./gradlew :app:testDebugUnitTest :app:lintDebug
python scripts/test_report.py app/build/test-results/testDebugUnitTest app/build/reports/lint-results-debug.xml
```

Gradle's console output is truncated and noisy; the XML files are the truth. Report counts ("464 tests, 0 failures,
0 lint errors, 63 warnings") and look at new lint warnings by id, not just errors. Lint rules that caught real bugs:
flows rebuilt on every composition, values not updating after a language change, missing plurals, and `NewApi`:
`LocalDate.ofInstant` needs API 34 and crashed the app on Android 8 to 13 (use `instant.atZone(zone).toLocalDate()`).
An emulator on the newest Android never shows that crash, so run lint before every release build.

To check that big values fit, put fixed large numbers (a six-digit score, a 365-day streak) into the screen for one
build, capture it, then restore the file and grep that the test values are gone before building again.

## Migration tests without MigrationTestHelper

1. Read the old schema from `app/schemas/<package>.AppDatabase/<n>.json` (the test's working directory is the module,
   so the relative path `schemas/...` works).
2. In a Robolectric test, create the database file at `context.getDatabasePath("<name>.db")` with
   `SQLiteDatabase.openOrCreateDatabase`, run each entity's `createSql` and each index's `createSql` (replace
   `${TABLE_NAME}` with the table name), then every `setupQueries` entry (it writes Room's identity hash), insert
   rows, and set `db.version = <n>`.
3. Open the real database through the app's own factory (which runs the migrations) and assert rows, defaults and sync
   flags.
4. Write through the Repository afterwards to prove the migrated schema is usable.

```kotlin
private fun createOldVersion(version: Int, inserts: List<String>) {
    val schema = JSONObject(File("schemas/com.example.AppDatabase/$version.json").readText()).getJSONObject("database")
    val file = context.getDatabasePath("app.db").apply { parentFile?.mkdirs(); delete() }
    SQLiteDatabase.openOrCreateDatabase(file, null).use { db ->
        val entities = schema.getJSONArray("entities")
        for (i in 0 until entities.length()) {
            val t = entities.getJSONObject(i); val name = t.getString("tableName")
            db.execSQL(t.getString("createSql").replace("\${TABLE_NAME}", name))
            val idx = t.optJSONArray("indices") ?: continue
            for (j in 0 until idx.length()) db.execSQL(idx.getJSONObject(j).getString("createSql").replace("\${TABLE_NAME}", name))
        }
        val setup = schema.getJSONArray("setupQueries")
        for (i in 0 until setup.length()) db.execSQL(setup.getString(i))
        inserts.forEach(db::execSQL)
        db.version = version
    }
}
```
