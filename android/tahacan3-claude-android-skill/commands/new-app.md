---
description: Start a new Android app from the skill's tested starter (Compose, Room, DataStore, navigation, tests, CI)
argument-hint: "[folder] [what the app does]"
---

Start a new native Android app for the user from the android skill's starter template. Load the `android` skill
first and follow its rules.

What the user gave: $ARGUMENTS

1. Get a short spec before writing anything. Ask only for what is missing, in one message:
   - the app's name, and a package id they own (`com.theirname.appname`; not `com.example`, Play refuses it),
   - the folder to create it in (must not exist yet, or be empty),
   - in one or two sentences, what the app keeps and the main screens.
2. Create the project with the script (Python 3.9+), from the skill folder:

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/skills/android/scripts/new_app.py" <folder> --package <package> --name "<App Name>" --git
   ```

   Add `--no-ci` if the user does not use GitHub. If the script is not there (directory edition), copy
   `skills/android/templates/starter/` by hand: rename the package folders and `com.example.starter`, `Starter`
   and `StarterApp` to the new names, set `app_name`, and copy `templates/android-ci.yml` to
   `.github/workflows/`. The Gradle wrapper is not in that edition: run `gradle wrapper --gradle-version 9.9.3`
   once in the new folder, or open it in Android Studio.
3. Build and test it as it is, before changing anything: `./gradlew :app:testDebugUnitTest :app:lintDebug`.
   Fix the environment (JDK 17+, `local.properties` with `sdk.dir`) if it fails; the template itself passes.
4. Turn the starter into the user's app, step by step, following the spec: rename `Item` to their main thing,
   change fields, screens and strings. Keep the layout (domain, data, ui) and the stateless `...Content`
   composables. Run the tests after each step.
5. For features beyond the starter, use the recipes in `skills/android/recipes/` (search, swipe to delete,
   bottom navigation, photos, daily reminder, CSV export, a second language), one at a time.
6. Finish with an emulator walk of the main screens (`references/device-testing.md`), never on the user's phone
   unless they ask. Report what was built, what was tested and what is left.

Do not commit or push without the user's OK.
