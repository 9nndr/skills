# Continuous integration (GitHub Actions)

A ready workflow is in [templates/android-ci.yml](../templates/android-ci.yml). It runs unit tests, lint and a debug
build on every push to `main` and on every pull request. Copy it to `.github/workflows/` and copy
`scripts/test_report.py` to `.github/scripts/` for the summary step.

## What it does and why

- **JDK 21 from Temurin**: the same major version as Android Studio's bundled JDK, so "works locally, fails in CI"
  is not a JDK difference. If the project sets a Gradle toolchain, match that instead.
- **`gradle/actions/setup-gradle`**: caches dependencies between runs and validates `gradle-wrapper.jar`, which would
  otherwise run unchecked code from the repository.
- **Debug build, not release**: a release build needs the upload key, and the upload key does not belong on a CI
  runner for a hobby or small team project. Test R8 locally (`release-build-and-r8.md`). If you do build releases in
  CI, keep the keystore in a secret, decode it in the job, and never print it.
- **`google-services.json` from a secret**: the file is ignored by git (`project-setup.md`). Encode it once with
  `base64 -w0 app/google-services.json` (macOS: `base64 -i app/google-services.json`) and save it as the repository
  secret `GOOGLE_SERVICES_JSON_B64`. On Windows, PowerShell encodes and saves it in one go without showing the value:
  `[Convert]::ToBase64String([IO.File]::ReadAllBytes("app\google-services.json")) | gh secret set GOOGLE_SERVICES_JSON_B64`. Pull requests from forks do not receive secrets, so the step is skipped there;
  if the build cannot run without the file, commit a placeholder for CI or move Firebase setup behind a build flag.
- **`gradlew` must be executable in git**: a project created or committed on Windows often stores `gradlew` without
  the executable bit, and the Linux runner stops with `./gradlew: Permission denied` (exit code 126). Check with
  `git ls-files -s gradlew` (`100755` is right, `100644` is not) and fix it once with
  `git update-index --chmod=+x gradlew`, then commit.
- **Concurrency group**: a new push to the same branch cancels the run already in progress.
- **`permissions: contents: read`**: the job only needs to read the code.
- **Reports uploaded on failure**: Gradle's console output is truncated; the XML and HTML reports show the real cause.

## Secrets in CI

- Anything in `local.properties` that the build reads (API base URLs, non-secret keys) must have a default or come
  from an environment variable in CI; `local.properties` is not in the repository. The default must also pass lint:
  an App Link host that falls back to `localhost` fails `lintDebug` with `AppLinkUrlError` in CI while local builds,
  which have the real host, pass. Use a reserved domain such as `example.invalid`.
- Never `echo` a secret or pass it as a command-line argument that the log shows. GitHub masks registered secrets in
  logs, but not values derived from them (a decoded file, a substring).
- Run a secret scanner (`security-and-privacy.md`) before making a repository public: CI history and old commits are
  public too.

## Instrumented tests in CI

Device tests (`connectedDebugAndroidTest`, see `testing.md`) need an emulator. On GitHub-hosted Linux runners, enable
KVM and use an emulator runner action, or use Gradle managed devices:

```kotlin
// app/build.gradle.kts
android {
    testOptions {
        managedDevices {
            localDevices {
                create("pixel6api34") {
                    device = "Pixel 6"
                    apiLevel = 34
                    systemImageSource = "aosp-atd"   // Automated Test Device image: smaller and faster
                }
            }
        }
    }
}
```

```bash
./gradlew pixel6api34DebugAndroidTest
```

Emulator jobs take several minutes and are flakier than unit tests. Run them on pull requests to `main` or nightly,
not on every push.
