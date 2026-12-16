# Architecture and data

## Layers

```
domain/   plain Kotlin: models and rules (streaks, schedules, scoring). No Android imports. Most tests live here.
data/     Room entities and DAOs, the Repository, sync, backup/export.
ui/       Compose screens and ViewModels.
platform  notifications, alarms, widgets, billing, sign-in: thin adapters that call the Repository.
```

Rules take everything they depend on as parameters, including the clock: `fun streak(entries, plan, today: LocalDate)`.
Reading `LocalDate.now()` inside a rule makes it untestable and breaks around midnight.

## Manual dependency container

A DI framework is optional. One container created in `Application.onCreate` is enough and easy to read:

```kotlin
class AppContainer(private val context: Context) {
    /** Lives as long as the process: sync, sharing, billing listeners. */
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val database by lazy { AppDatabase.create(context) }
    val repository by lazy { Repository(database, scope = scope) }
    val billing by lazy { Billing(context, scope) }
}

class MyApp : Application() {
    val container by lazy { AppContainer(this) }
}

// Receivers, widgets and workers reach it the same way:
val Context.container get() = (applicationContext as MyApp).container
```

### When to move to Hilt

The manual container stops paying off when the graph grows: many ViewModels with constructor parameters (each needs
a hand-written factory), several feature modules, or a team that already knows Hilt. Signs it is time: factories
copied between screens, tests that build half the container by hand, objects created twice by accident.
A tested step-by-step conversion of the starter, including a build fix needed with Kotlin 2.5, is in
[../recipes/hilt-migration.md](../recipes/hilt-migration.md).

```kotlin
@HiltAndroidApp class MyApp : Application()

@Module @InstallIn(SingletonComponent::class)
object DataModule {
    @Provides @Singleton fun database(@ApplicationContext c: Context) = AppDatabase.create(c)
    @Provides @Singleton fun repository(db: AppDatabase, @AppScope scope: CoroutineScope) = Repository(db, scope = scope)
}

@HiltViewModel
class TodayViewModel @Inject constructor(private val repo: Repository) : ViewModel()

// In a composable: val vm: TodayViewModel = hiltViewModel()
```

- Hilt runs annotation processing through KSP (`com.google.dagger.hilt.android` plugin plus `ksp(hilt-compiler)`);
  it adds build time, and errors point at generated code. Koin is a runtime alternative without code generation:
  simpler errors, but a missing binding fails at run time instead of at compile time.
- `@AndroidEntryPoint` is needed on every activity, fragment, service and receiver that injects; widgets and workers
  need `@HiltWorker` with `HiltWorkerFactory` or an `EntryPoint`.
- Migrate one layer at a time: let Hilt provide the objects the container already builds, then delete the container.
  Keep the rules in `domain/` free of DI annotations; they stay plain functions either way.

## One Repository

All reads and writes go through one class. It owns transactions, so a write and its side effects (for example
recomputing a derived table) happen in one `db.withTransaction { }`. Inject `now: () -> Long` and
`today: () -> LocalDate` so tests can pin time.

## Room

- `exportSchema = true` and commit `app/schemas/`. Bump `version` for every schema change and add a `Migration`;
  never use `fallbackToDestructiveMigration` in an app with user data.
- SQLite cannot drop or retype a column on older Android versions. Recreate the table: create `x_new`, copy, drop,
  rename, recreate indexes, all inside the migration.
- Moving data between tables (e.g. one note per entry becomes many notes) is a migration too: give moved rows new
  ids and mark them "not yet synced" so sync uploads them.
- **Test migrations.** `MigrationTestHelper` breaks on Windows paths (it splits the database name on `/`). A portable
  alternative: in a Robolectric test, create the old schema with raw SQL taken from `app/schemas/<n>.json`, insert
  rows, open the real database (which runs the migrations) and assert the rows. Also run the migration once on an
  emulator that holds real data from the previous build.
- Use `null` for "never happened" (never synced, never shown). `0` looks like a real timestamp; a sync layer once
  treated `0 == 0` as "already uploaded" and never uploaded old rows.
- Room's in-memory database with `.allowMainThreadQueries()` is the right tool for Repository tests.

## Settings with DataStore

Small key-value state (theme, language, "onboarding seen", last sync time) goes in Preferences DataStore, not Room and
not `SharedPreferences`. `SharedPreferences` reads on the main thread and `apply()` can block in `onPause`, which
shows up as ANRs.

```kotlin
// One instance per file per process: the delegate must be top-level. Two DataStores on the same file throw.
private val Context.settingsStore by preferencesDataStore(name = "settings")

class Settings(private val context: Context) {
    private object Keys {
        val theme = stringPreferencesKey("theme")
        val onboardingDone = booleanPreferencesKey("onboarding_done")
    }

    val theme: Flow<Theme> = context.settingsStore.data
        .catch { if (it is IOException) emit(emptyPreferences()) else throw it }   // corrupt or unreadable file
        .map { prefs -> prefs[Keys.theme]?.let(Theme::valueOf) ?: Theme.SYSTEM }
        .distinctUntilChanged()

    suspend fun setTheme(theme: Theme) {
        context.settingsStore.edit { it[Keys.theme] = theme.name }
    }
}
```

- Put `Settings` in the container next to the Repository; ViewModels read it as a `Flow` like everything else.
- Store enums by `name`, not `ordinal`: reordering the enum would silently change every user's setting.
- Never rename a key without migrating it: the old value is just gone. Use `produceMigrations` on the delegate to
  copy from `SharedPreferences` or from an old key once.
- Reading a value at start-up (for example the theme before the first frame) is a suspend call. Do not wrap it in
  `runBlocking` on the main thread; show the splash screen until the first value arrives
  (`installSplashScreen().setKeepOnScreenCondition { state.value == null }`).
- For typed, structured settings use Proto DataStore or a `@Serializable` class with a custom `Serializer`. Anything
  that grows into a list of records belongs in Room.
- DataStore files live in `files/datastore/`. Decide whether automatic backup should include them
  (`security-and-privacy.md`): settings usually yes, tokens and device ids no.
- In tests, create the store on a temporary file with `PreferenceDataStoreFactory.create(scope = testScope) {
  tmpFolder.newFile("test.preferences_pb") }`, one file per test.

## Flows

- DAOs return `Flow`; the Repository maps rows to domain models. ViewModels combine flows and expose
  `StateFlow` with `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initial)`.
- **Share expensive flows.** If many collectors (several screens, widgets, background jobs) read "all entries", each
  collector runs its own query and its own grouping on every change. Share it once in the process scope:

  ```kotlin
  val allEntries: Flow<Map<Long, Entries>> = dao.all().map(::groupByItem).let { flow ->
      if (scope == null) flow   // tests construct the Repository without a scope
      else flow.shareIn(scope, SharingStarted.WhileSubscribed(5_000, replayExpirationMillis = 0), replay = 1)
  }
  ```

  `replayExpirationMillis = 0` drops the cached value when the upstream stops, so a collector that arrives later
  never sees stale data first. The mapping now runs on the scope's dispatcher instead of the main thread.
- `first()` on a shared flow returns the cached value; right after a write it may be the pre-write value for a few
  milliseconds. Code that writes and immediately reads should read from the DAO directly.
- Debounce flows that trigger heavy work (widget refresh): `combine(...).distinctUntilChanged().debounce(300)`.

## Coroutines

- `Dispatchers.IO` for database and network in long-lived scopes; Room's suspend functions already switch threads.
- Never `GlobalScope`. Process-wide work uses the container's `scope` (with `SupervisorJob` so one failure does not
  cancel the rest).
- An irreversible multi-step operation (delete account: cloud data, then auth account, then local data) must run in
  the process scope, not in a screen's scope. When the account is deleted the session ends, the screen closes, and a
  screen-scoped coroutine is cancelled before the local data is wiped.

## Keys and identity for sync

- Give every syncable row a device-independent id (UUID) at creation. Local autoincrement ids are fine for joins on
  the device but must not travel.
- Keep `updatedAt` (ms) and a nullable `syncedAt` on every syncable row; deletes leave a tombstone (id, type, time) so
  other devices delete too.
- Prefer an append-only event log for balances and collections (e.g. "pack opened", "coins spent"): two devices merge
  events without conflicts, and the state is recomputed from events.
