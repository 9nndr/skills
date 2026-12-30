# Koin AppModule Template

**Location:** `shared/src/commonMain/kotlin/<pkg>/di/AppModule.kt`

## Entry Point

```kotlin
fun initKoin(config: KoinAppDeclaration? = null) {
    startKoin {
        config?.invoke(this)
        modules(appModules())
    }
}

fun appModules() = listOf(commonModule, platformModule, coroutineModule)

expect val platformModule: Module
```

## coroutineModule

```kotlin
val coroutineModule = module {
    single<CoroutineScope>(named("app")) { CoroutineScope(SupervisorJob() + Dispatchers.Default) }
}
```

## commonModule (skeleton)

```kotlin
val commonModule = module {
    // ---- Core ----
    single { Json { ignoreUnknownKeys = true; isLenient = true } }
    single { createHttpClient(get(), get()) }

    // ---- Utils ----
    single { IdGenerator() }
    single { SyncErrorBus() }

    // ---- Session ----
    single<SessionManager> { SessionManagerImpl(get()) }
    // Domain-owned port used by use cases (see templates/usecase.kt.md):
    single<SessionProvider> { get<SessionManager>() }

    // ---- Firebase (if using gitlive) ----
    single<FirebaseAuth> { Firebase.auth }
    single<FirebaseFirestore> { Firebase.firestore }
    single<FirebaseFunctions> { Firebase.functions }

    // ---- SqlDelight ----
    single { <Pkg>Database(driver = get()) }
    single { get<<Pkg>Database>().<entity>Queries }
    single { <Entity>Dao(queries = get()) }

    // ---- Remote DataSources ----
    single<<Entity>RemoteDataSource> { <Entity>RemoteDataSourceService(get(), get()) }

    // ---- Repositories ----
    single<<Entity>Repository> {
        <Entity>RepositoryImpl(
            remote = get(),
            local = get(),
            sessionManager = get(),
            applicationScope = get(named("app")),
            idGenerator = get(),
            syncErrorBus = get(),
        )
    }

    // ---- UseCases ----
    single { Observe<Entities>UseCase(get()) }
    single { Create<Entity>UseCase(get(), get(), get()) }
    single { Delete<Entity>UseCase(get()) }
    single { ValidateSessionUseCase(get(), get()) }
    single { StartSyncsUseCase(get()) }
    single { StopSyncsUseCase(get()) }
    single { GetUserProfileUseCase(get()) }

    // ---- UseCases bundles ----
    single { <Feature>UseCases(observe = get(), create = get(), delete = get()) }

    // ---- Shell VM (single!) ----
    single {
        MainViewModel(
            sessionManager = get(),
            startSyncsUseCase = get(),
            stopSyncsUseCase = get(),
            validateSessionUseCase = get(),
            getUserProfileUseCase = get(),
            notificationHandler = get(),
        )
    }

    // ---- Feature ViewModels (factory!) ----
    factory { <Feature>ViewModel(get()) }
}

fun createHttpClient(engine: HttpClientEngine, json: Json) = HttpClient(engine) {
    install(ContentNegotiation) { json(json) }
    install(Logging) { level = LogLevel.INFO }
    install(HttpTimeout) {
        connectTimeoutMillis = 30_000
        socketTimeoutMillis = 60_000
        requestTimeoutMillis = 60_000
    }
}
```

## Platform Modules

**`androidMain/.../di/AppModule.android.kt`**
```kotlin
actual val platformModule: Module = module {
    single<HttpClientEngine> { OkHttp.create() }
    single<SqlDriver> { DatabaseDriverFactory(androidContext()).createDriver() }
    single { KeyValueStorage(androidContext()) }
}
```

**`iosMain/.../di/AppModule.ios.kt`**
```kotlin
actual val platformModule: Module = module {
    single<HttpClientEngine> { Darwin.create() }
    single<SqlDriver> { DatabaseDriverFactory().createDriver() }
    single { KeyValueStorage() }
}
```

## App-Side Init

**Android `MyApplication.kt`:**
```kotlin
class MyApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        initKoin {
            androidContext(this@MyApplication)
            androidLogger()
        }
    }
}
```

## KoinHelper (iosMain) — Swift entry points

Swift can't call Koin's `get<T>()` directly, so expose top-level factory functions from `iosMain`. SKIE/ObjC export surfaces them as `KoinHelperKt.*`.

**`shared/src/iosMain/kotlin/<pkg>/di/KoinHelper.kt`**
```kotlin
package <pkg>.di

import org.koin.mp.KoinPlatform
import org.koin.core.parameter.parametersOf

fun doInitKoin() = initKoin()

// One top-level function per ViewModel Swift needs:
fun <feature>ViewModel(): <Feature>ViewModel = KoinPlatform.getKoin().get()

// With runtime parameters (matches `factory { params -> ... }` definitions):
fun <feature>DetailViewModel(id: String): <Feature>DetailViewModel =
    KoinPlatform.getKoin().get(parameters = { parametersOf(id) })

// Non-ViewModel singletons Swift needs directly:
fun sessionManager(): SessionManager = KoinPlatform.getKoin().get()
fun syncErrorBus(): SyncErrorBus = KoinPlatform.getKoin().get()
```

Swift usage:
```swift
let vm = KoinHelperKt.<feature>ViewModel()
let detailVm = KoinHelperKt.<feature>DetailViewModel(id: itemId)
```

## App-Side Init (continued)

**iOS `iOSApp.swift`:**
```swift
init() { KoinHelperKt.doInitKoin() }
```