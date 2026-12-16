# fastlane — `snapshot` (iOS) and `screengrab` (Android)

Confidence marks: `[verified]` / `[snippet]` / `[unverified]` as defined in SKILL.md.
`docs.fastlane.tools` was blocked during recon; everything marked `[verified]` here was read off
fastlane's own source or docs repo on `raw.githubusercontent.com`.

---

# iOS — `fastlane snapshot`

## Setup

`[verified: fastlane docs getting-started/ios/screenshots.md]`

1. Create a **UI Test target** in the Xcode project.
2. Run `fastlane snapshot init` in the project folder.
3. Add the generated `./SnapshotHelper.swift` to the **UI Test target**.
4. Create and enable a **shared** Xcode scheme for the UI Test target.
5. Objective-C only: add the bridging header `#import "MYUITests-Swift.h"`.

## Test code

```swift
class MyUITests: XCTestCase {
    override func setUp() {
        let app = XCUIApplication()
        setupSnapshot(app)
        app.launch()
    }

    func testScreenshots() {
        snapshot("01LoginScreen")
        app.buttons["Sign In"].tap()
        snapshot("02Dashboard")
    }
}
```

`[verified: same docs page]`. Objective-C form, verbatim:

```objective-c
XCUIApplication *app = [[XCUIApplication alloc] init];
[Snapshot setupSnapshot:app waitForAnimations:NO];
[app launch];
```

Exact public signatures `[verified: snapshot/lib/assets/SnapshotHelper.swift]`:

```swift
@MainActor func setupSnapshot(_ app: XCUIApplication, waitForAnimations: Bool = true)
@MainActor func snapshot(_ name: String, waitForLoadingIndicator: Bool)
@MainActor func snapshot(_ name: String, timeWaitingForIdle timeout: TimeInterval = 20)
```

`setupSnapshot` injects the launch arguments `-FASTLANE_SNAPSHOT YES` and `-ui_testing`, and reads
language/locale from files in the cache directory. On-simulator screenshots land in
`Library/Caches/tools.fastlane/screenshots`, named `{simulator}-{name}.png`, where `{simulator}`
comes from `SIMULATOR_DEVICE_NAME` (a `Clone X of ` prefix is stripped for parallel runs)
`[verified: SnapshotHelper.swift]`.

Branch on the injected argument to load fixture data — the argument name is `[verified]`, the
`ProcessInfo` check is the conventional way to read it `[unverified]`:

```swift
if ProcessInfo.processInfo.arguments.contains("-FASTLANE_SNAPSHOT") {
    // load the seeded store, stub the network layer
}
```

## Snapfile

```ruby
# fastlane/Snapfile
devices([
  "iPhone 17 Pro Max",
  "iPad Pro 13-inch (M4)"
])

languages([
  "en-US",
  "de-DE"
])

scheme("MyAppUITests")
output_directory("./fastlane/screenshots")

clear_previous_screenshots(true)
erase_simulator(true)
localize_simulator(true)
override_status_bar(true)
disable_slide_to_type(true)
dark_mode(false)
concurrent_simulators(true)
```

The generated template containing `languages([...])`, `# output_directory`,
`# clear_previous_screenshots`, `# project` is `[verified: fastlane docs]`. Every other key above is
`[verified: snapshot/lib/snapshot/options.rb]`; the exact Ruby-DSL formatting is conventional.

## Options that matter

`[verified: snapshot/lib/snapshot/options.rb]`

| Key | Env var | Default | Note |
| :--- | :--- | :--- | :--- |
| `devices` | — | nil | simulator names |
| `languages` | — | `['en-US']` | |
| `launch_arguments` | `SNAPSHOT_LAUNCH_ARGUMENTS` | `['']` | your seed-data channel |
| `output_directory` | `SNAPSHOT_OUTPUT_DIRECTORY` | `fastlane/screenshots` or `screenshots` | |
| `clear_previous_screenshots` | `SNAPSHOT_CLEAR_PREVIOUS_SCREENSHOTS` | `false` | |
| `reinstall_app` | `SNAPSHOT_REINSTALL_APP` | `false` | |
| **`erase_simulator`** | `SNAPSHOT_ERASE_SIMULATOR` | `false` | factory-resets sims — the determinism lever |
| **`headless`** | `SNAPSHOT_HEADLESS` | **`true`** | opposite of what people assume |
| **`override_status_bar`** | `SNAPSHOT_OVERRIDE_STATUS_BAR` | `false` | drives `simctl status_bar override` for you |
| `override_status_bar_arguments` | `SNAPSHOT_OVERRIDE_STATUS_BAR_ARGUMENTS` | nil | raw status_bar flags |
| `localize_simulator` | `SNAPSHOT_LOCALIZE_SIMULATOR` | `false` | sets the sim's **system** language too |
| `dark_mode` | `SNAPSHOT_DARK_MODE` | nil | |
| **`concurrent_simulators`** | `SNAPSHOT_EXECUTE_CONCURRENT_SIMULATORS` | **`true`** | |
| `number_of_retries` | `SNAPSHOT_NUMBER_OF_RETRIES` | `1` | |
| `stop_after_first_error` | `SNAPSHOT_BREAK_ON_FIRST_ERROR` | `false` | |
| `disable_slide_to_type` | `SNAPSHOT_DISABLE_SLIDE_TO_TYPE` | `false` | kills a prompt that pollutes shots |
| `add_photos` / `add_videos` | `SNAPSHOT_PHOTOS` / `SNAPSHOT_VIDEOS` | nil | seed the media library |
| `scheme` | `SNAPSHOT_SCHEME` | nil | must be the UI-test scheme |
| `ios_version` | — | nil | latest by default |
| `only_testing` / `skip_testing` | — | nil | select specific test cases |
| `result_bundle` | `SNAPSHOT_RESULT_BUNDLE` | `false` | |

## Running

```bash
fastlane snapshot
fastlane snapshot --devices "iPhone 17 Pro Max" --languages "en-US"
fastlane snapshot --erase_simulator --dark_mode --clear_previous_screenshots
fastlane deliver          # upload screenshots + metadata to App Store Connect
```

`[verified: fastlane docs]` for the commands and for the fact that `deliver` transfers screenshots
from `fastlane/screenshots`. The assembled output path
`fastlane/screenshots/<locale>/<device>-<name>.png` is half verified: the `<device>-<name>.png`
filename comes from SnapshotHelper.swift `[verified]`, the per-locale directory nesting is
`[unverified]`. Run once and read the real tree before scripting against it.

---

# Android — `fastlane screengrab`

## Gradle and manifest

```groovy
// app/build.gradle
androidTestImplementation 'tools.fastlane:screengrab:x.x.x'
androidTestImplementation 'androidx.test:runner:<ver>'
androidTestImplementation 'androidx.test:rules:<ver>'
```

The screengrab coordinate is `[verified: fastlane docs getting-started/android/screenshots.md]`.
The two `androidx.test` coordinates are `[unverified]` — they are implied by screengrab's default
instrumentation runner `androidx.test.runner.AndroidJUnitRunner` `[verified: screengrab
options.rb]` and by `ActivityTestRule`/`GrantPermissionRule` usage. As of screengrab **2.0.0** all
Android test deps are AndroidX and it requires API 18+ `[snippet]`.

Debug manifest permissions, verbatim `[verified: same docs page]`:

```xml
<uses-permission android:name="android.permission.DISABLE_KEYGUARD"/>
<uses-permission android:name="android.permission.WAKE_LOCK"/>
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.CHANGE_CONFIGURATION" />
```

## The test hook

```java
@RunWith(JUnit4.class)
public class ExampleInstrumentedTest {
    @ClassRule
    public static final LocaleTestRule localeTestRule = new LocaleTestRule();

    @Rule
    public ActivityTestRule<MainActivity> activityRule =
        new ActivityTestRule<>(MainActivity.class);

    @Test
    public void testTakeScreenshot() {
        Screengrab.screenshot("before_button_click");
        onView(withId(R.id.fab)).perform(click());
        Screengrab.screenshot("after_button_click");
    }
}
```

`[verified: same docs page]`. The `@ClassRule LocaleTestRule` is what makes the `locales([...])`
list actually change the app's locale per run — without it the locale list has no effect
`[snippet]`.

## Screengrabfile

```ruby
# fastlane/Screengrabfile
app_package_name('com.example.myapp')
use_tests_in_packages(['com.example.myapp.screenshots'])
# or: use_tests_in_classes(['com.example.myapp.screenshots.MainScreenshotTest'])

locales(['en-US', 'fr-FR', 'de-DE'])
clear_previous_screenshots(true)
reinstall_app(true)      # the real "clean app state" lever — see the -w note below
device_type('phone')
```

File shape `[snippet]`; every key `[verified: screengrab/lib/screengrab/options.rb]`.

## Options that matter

`[verified: screengrab/lib/screengrab/options.rb]`

| Key | Short | Env var | Default |
| :--- | :--- | :--- | :--- |
| `locales` | `-q` | — | `['en-US']` |
| `clear_previous_screenshots` | — | `SCREENGRAB_CLEAR_PREVIOUS_SCREENSHOTS` | `false` |
| `output_directory` | `-o` | `SCREENGRAB_OUTPUT_DIRECTORY` | `fastlane/metadata/android` |
| `app_package_name` | `-a` | `SCREENGRAB_APP_PACKAGE_NAME` | from Appfile |
| `tests_package_name` | — | `SCREENGRAB_TESTS_PACKAGE_NAME` | — |
| `use_tests_in_packages` | `-p` | `SCREENGRAB_USE_TESTS_IN_PACKAGES` | — |
| `use_tests_in_classes` | `-l` | `SCREENGRAB_USE_TESTS_IN_CLASSES` | — |
| `launch_arguments` | `-e` | `SCREENGRAB_LAUNCH_ARGUMENTS` | — |
| `test_instrumentation_runner` | — | `SCREENGRAB_TEST_INSTRUMENTATION_RUNNER` | `androidx.test.runner.AndroidJUnitRunner` |
| **`device_type`** | `-d` | `SCREENGRAB_DEVICE_TYPE` | `phone` |
| **`reinstall_app`** | — | `SCREENGRAB_REINSTALL_APP` | `false` |
| `exit_on_test_failure` | — | `EXIT_ON_TEST_FAILURE` | `true` |
| `specific_device` | `-s` | `SCREENGRAB_SPECIFIC_DEVICE` | — |
| `app_apk_path` | `-k` | `SCREENGRAB_APP_APK_PATH` | last matching `app-debug.apk` |
| `tests_apk_path` | `-b` | `SCREENGRAB_TESTS_APK_PATH` | last matching test APK |
| `use_timestamp_suffix` | — | `SCREENGRAB_USE_TIMESTAMP_SUFFIX` | `true` |
| `adb_host` | — | `SCREENGRAB_ADB_HOST` | — |

**`device_type` values: `phone`, `sevenInch`, `tenInch`, `tv`, `wear`** `[verified: options.rb]` —
these map one-to-one onto the Play Console screenshot slots.

## The `-w` flag — a correction

`-w` in screengrab is **not** a clear-app-data flag. It is passed straight through to
`am instrument`, where it means *wait for instrumentation to finish*
`[verified: screengrab/lib/screengrab/runner.rb]`:

```ruby
instrument_command = ["-s #{device_serial.shellescape} shell am instrument --no-window-animation -w",
                      "-e testLocale #{locale.shellescape.shellescape}"]
```

That same file **never runs `pm clear`** `[verified: runner.rb]`. To get a clean app state, use
`reinstall_app: true` `[verified: options.rb]` or run `adb shell pm clear <package>` yourself before
the run `[unverified]`.

Other behaviour worth knowing, all `[verified: runner.rb]`:

- `--no-window-animation` is passed on every run — screengrab already suppresses animations.
- `--no-hidden-api-checks` is added for SDK 28+.
- Screenshot retrieval is `adb -s <serial> pull <device_path> <tempdir>`, with a `tar` fallback when
  permission is denied.
- Clearing previous device-side screenshots is `adb -s <serial> shell rm -rf <path>`.

## Running

```bash
./gradlew assembleDebug assembleAndroidTest
fastlane screengrab
fastlane screengrab --locales en-US,fr-FR --device_type sevenInch
fastlane supply    # uploads metadata + screenshots to Play
```

`[verified: fastlane docs]`

## Where the files must land for `supply`

```
fastlane/metadata/android/
└── en-US/
    └── images/
        ├── icon.png                  # 512x512
        ├── featureGraphic.png        # 1024x500
        ├── tvBanner.png
        ├── phoneScreenshots/
        │   ├── 1_en-US.png
        │   └── 2_en-US.png
        ├── sevenInchScreenshots/
        ├── tenInchScreenshots/
        ├── tvScreenshots/
        └── wearScreenshots/
```

`[verified: supply/lib/supply/setup.rb]` for the tree; the metadata root is
`fastlane/metadata/android/` when fastlane is in use, otherwise `metadata/` `[verified]`.

- `supply init` writes screenshots as `images/{screenshot_type}/{counter}_{language}.{ext}`; on
  **upload** supply globs `images/{screenshot_type}/*.{png,jpg,jpeg}`, so any filename works —
  ordering is **lexicographic**, which is why the numeric prefixes exist
  `[verified: setup.rb + uploader.rb]`.
- Non-screenshot images are `images/{image_type}.{ext}` `[verified: setup.rb]`.
- All metadata files must be UTF-8; invalid byte sequences raise `[verified: uploader.rb]`.

The screengrab side of the same path —
`fastlane/metadata/android/<locale>/images/<deviceType>Screenshots/` — is `[unverified]` for the
exact subdirectory naming, though the `fastlane/metadata/android` root and the `deviceType` values
are both `[verified]`. Run screengrab once and inspect.
