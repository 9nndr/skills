---
description: Add a common feature to an Android app from a tested recipe (search, swipe to delete, tabs, photos, reminder, CSV, language)
argument-hint: "[feature]"
---

Add a feature to the user's Android app in this project. Load the `android` skill first and follow its rules.

Feature asked for: $ARGUMENTS

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/android/recipes/README.md` and pick the recipe that fits. If none does,
   say so and build it with the skill's references instead, the same way (rule, tests, UI, check).
   If no feature was named, list the recipes in one line each and ask which one.
2. Read the project before changing it: package, entity and repository names, how screens and ViewModels are
   built, the Room version and whether schemas are exported. Map the recipe's names (`Item`, `ItemRepository`,
   `com.example.starter`) to the project's.
3. Apply the recipe in its order. Keep the project's own style where it differs from the recipe's. If the recipe
   changes the database, write the migration and its test; never `fallbackToDestructiveMigration`.
4. Run the unit tests and lint after the change (`./gradlew :app:testDebugUnitTest :app:lintDebug`), plus any test
   the recipe adds. Fix failures before going on.
5. Do the recipe's "Check on the emulator" steps on an emulator (`adb -s emulator-NNNN`), never on the user's
   phone unless they ask. If the recipe touches anything looked up by name (serialization, reflection), build the
   release variant too.
6. Report what changed (files), what was tested, and anything the user still has to do (strings to translate,
   a permission text, a store form).

Do not commit or push without the user's OK.
