# Moving from the manual container to Hilt

The starter builds its objects by hand in `AppContainer` (`references/architecture-and-data.md` explains why that is
enough for a small app). Move to Hilt when the container is painful: many objects with their own dependencies, scoped
objects (per screen, per user), several modules with separate teams, or many workers and receivers that each need
the same graph. For a one-screen-per-feature app with five objects it adds build time and annotations for no gain.

This recipe converts the starter's three ViewModels and its container; the starter's tests stay unchanged.

## 1. Dependencies and plugin

```toml
# libs.versions.toml
hilt = "2.61"
hiltNavigationCompose = "1.4.0"
# [libraries]
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
hilt-compiler = { group = "com.google.dagger", name = "hilt-android-compiler", version.ref = "hilt" }
androidx-hilt-navigation-compose = { group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }
# [plugins]
hilt = { id = "com.google.dagger.hilt.android", version.ref = "hilt" }
```

```kotlin
// build.gradle.kts (root): alias(libs.plugins.hilt) apply false
// app/build.gradle.kts
plugins { alias(libs.plugins.hilt) }          // after the ksp plugin
dependencies {
    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
    implementation(libs.androidx.hilt.navigation.compose)
}

// Hilt 2.61's processor bundles a Kotlin metadata reader that only knows Kotlin up to 2.4. With Kotlin 2.5 the build
// fails with "Provided Metadata instance has version 2.5.0, while maximum supported version is 2.4.0". Align it:
configurations.configureEach {
    resolutionStrategy.force("org.jetbrains.kotlin:kotlin-metadata-jvm:${libs.versions.kotlin.get()}")
}
```

Remove the `force` block once a Hilt release supports your Kotlin version.

## 2. Replace the container with a module

```kotlin
@HiltAndroidApp
class MyApp : Application()          // the AppContainer class and Context.container are deleted

// di/AppModule.kt
@Module
@InstallIn(SingletonComponent::class)
object AppModule {
    @Provides @Singleton
    fun database(@ApplicationContext context: Context): AppDatabase = AppDatabase.create(context)

    @Provides
    fun itemDao(database: AppDatabase): ItemDao = database.itemDao()

    @Provides @Singleton
    fun itemRepository(dao: ItemDao): ItemRepository = ItemRepository(dao)

    @Provides @Singleton
    fun settings(@ApplicationContext context: Context): Settings = Settings(context)
}
```

`@Provides` keeps the data classes free of annotations. Put `@Inject constructor` on a class only when you own it and
it has one obvious constructor.

## 3. ViewModels

```kotlin
@HiltViewModel
class ItemListViewModel @Inject constructor(repository: ItemRepository) : ViewModel() { /* body unchanged */ }

@HiltViewModel
class SettingsViewModel @Inject constructor(private val settings: Settings) : ViewModel() { /* unchanged */ }

// The edit screen reads its id from the navigation route. Hilt hands the route's arguments over as a SavedStateHandle.
@HiltViewModel
class ItemEditViewModel(private val id: Long?, private val repository: ItemRepository) : ViewModel() {
    @Inject
    constructor(savedStateHandle: SavedStateHandle, repository: ItemRepository) :
        this(savedStateHandle.toRoute<EditRoute>().id.takeIf { it != EditRoute.NEW }, repository)
    /* body unchanged */
}
```

Keeping the plain `(id, repository)` constructor means the existing ViewModel tests do not change. Delete every
`companion object { val Factory ... }` and the `CreationExtras.container()` helper. In the screens:

```kotlin
viewModel: ItemListViewModel = hiltViewModel()    // import androidx.hilt.navigation.compose.hiltViewModel
```

## 4. Activity, receivers, widgets, workers

```kotlin
@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    @Inject lateinit var settings: Settings        // available from onCreate (super.onCreate injects it)
```

- A `BroadcastReceiver` or `Service` takes `@AndroidEntryPoint` too. Call `super.onReceive` first in a receiver.
- A Glance widget, or any class Android creates itself, reaches the graph through an entry point:

  ```kotlin
  @EntryPoint @InstallIn(SingletonComponent::class)
  interface WidgetEntryPoint { fun items(): ItemRepository }

  val items = EntryPointAccessors.fromApplication(context.applicationContext, WidgetEntryPoint::class.java).items()
  ```

- A `WorkManager` worker uses `@HiltWorker` with `@AssistedInject` and the Hilt work dependency (not tried here).

## What was checked

A fresh app from the starter, converted with the steps above: unit tests, lint and the release build with R8 pass; on
the emulator the list opens, an item is added and saved, tapping it opens the edit screen with the right item (the id
came through `SavedStateHandle`), and the data is still there after killing and restarting the app.

Not tried: instrumented tests with `@HiltAndroidTest`, widgets or receivers with entry points, WorkManager workers,
multi-module projects.

## Pitfalls

- **Build time.** Hilt adds an annotation-processing step to every build; measure `assembleDebug` before and after, on
  the machine and the CI runner you really use.
- **One owner per object.** Do not keep `AppContainer` next to Hilt; two graphs build two databases, and Room then
  answers from different instances.
- **Tests that build a ViewModel by hand still work.** Tests of whole screens with Hilt need `@HiltAndroidTest` and a
  test application; start with the plain ViewModel tests and add those only if needed.
- **Update the project's `CLAUDE.md`** (the starter's mentions `AppContainer`) so later changes use `@Provides` and
  `@HiltViewModel`.
