# Starter

Native Android app: Kotlin, Jetpack Compose, Room, DataStore. Created from the android skill's starter template.

## Layout

- `domain/`: plain Kotlin models and rules. No Android imports. Most tests live here.
- `data/`: Room entities and DAOs, `ItemRepository`, `Settings` (DataStore).
- `ui/`: one folder per screen; each screen has a ViewModel exposing one `StateFlow` and a stateless `...Content`
  composable that tests and previews use.
- `StarterApp.kt`: `AppContainer` builds every shared object once; reach it with `context.container`.

## Commands

```bash
./gradlew :app:testDebugUnitTest :app:lintDebug      # unit tests and lint, before every commit
./gradlew :app:assembleDebug                         # debug APK
./gradlew :app:assembleRelease                       # R8 release build; walk it on an emulator before shipping
```

## Rules

- Every user-visible text goes in `res/values/strings.xml` (and every `values-xx/` copy).
- Rules take time as a parameter (`now`, `today`); they never read the clock themselves.
- Schema change: bump the database version, add a migration and a migration test. Never destructive migration.
- Every adb command names its device (`adb -s emulator-5554 ...`). Nothing destructive on a real phone.
- A change is done when tests and lint pass and it was seen working on an emulator in light and dark theme.
