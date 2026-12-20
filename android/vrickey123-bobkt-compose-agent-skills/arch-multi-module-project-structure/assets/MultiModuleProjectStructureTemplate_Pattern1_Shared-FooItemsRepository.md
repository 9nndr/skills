```
project-root/
├── app/                                    # MainActivity-Compose hook, AppNavHost
│   ├── ui/
│   │   ├── MainActivity                    # Single Activity app entry point that hosts App Composable
│   │   ├── MainApplication
│   │   ├── App                             # Root Composable that hosts the AppScaffold
│   │   └── AppScaffold                     # Material3 Composable Root for App Bar, Bottom Nav, Nav Drawer, etc
│   ├── navigation/
│   │   ├── AppNavHost
│   │   ├── FooListNavGraph
│   │   └── FooDetailNavGraph
│   └── di/
│       └── AppHiltModule
├── feature/
│   ├── foo-list/                           # UI + ViewModels
│   │   └── ui/
│   │       ├── FooListRoute                # Stateful Route Composable
│   │       ├── FooListScreen               # Stateless Screen Composable
│   │       ├── FooListViewModel            # Screen ViewModel
│   │       ├── FooListItemCard             # List Item Card component
│   │       └── FooListUiState              # UI state wrapper for FooList feature
│   ├── foo-list-data/                      # domain + data + Hilt wiring
│   │   ├── repository/
│   │   │   ├── OfflineFirstFooItemsRepository  # Implementation
│   │   │   └── FooItemRemoteMediator       # Paging 3 cursor pagination mediator
│   │   ├── di/
│   │   │   └── FooListHiltModule           # Hilt dependency injection & lifecycle scope
│   │   └── mapper/
│   │       └── FooItemMapper               # Extension functions mapping NetworkItem/ItemEntity to FooItem
│   ├── foo-list-api/                       # API for horizontal modules: pure Kotlin domain models, usecases, & repository interfaces
│   │   └── domain/
│   │       ├── model/
│   │       │   ├── FooItem                 # FooItem domain model
│   │       │   ├── FooCounters             # FooCounters value object
│   │       │   ├── FooActions              # FooActions value object
│   │       │   ├── FooActionKind           # FooActionKind enum
│   │       ├── repository/
│   │       │   └── FooItemsRepository      # Interface (pure Kotlin)
│   │       └── usecase/
│   │           ├── GetFooItemsUseCase      # UseCase (pure Kotlin)
│   │           └── PerformFooActionUseCase # Public domain use case (pure Kotlin)
│   ├── foo-detail/                         # UI + ViewModels (imports :feature:foo-list-api)
│   │   └── ui/
│   │       ├── FooDetailRoute              # Stateful Route Composable
│   │       ├── FooDetailScreen             # Stateless Screen Composable
│   │       ├── FooDetailViewModel          # Detail ViewModel (backed by FooItemsRepository from foo-list-api)
│   │       └── FooDetailUiState            # UI state wrapper for FooDetail feature
│   ├── foo-detail-data/                    # domain + Hilt wiring (combines item from FooItemsRepository with comments)
│   │   └── di/
│   │       └── FooDetailHiltModule         # Hilt dependency injection & lifecycle scope
│   └── foo-detail-api/                     # API for horizontal modules: pure Kotlin domain models, usecases, & repository interfaces
│       └── domain/
│           ├── model/
│           │   └── FooItemDetail           # Detail presentation model (FooItem + comments)
│           └── usecase/
│               └── GetFooItemDetailUseCase # Public domain use case (pure Kotlin) that maps FooItems + comments
└── core/
    ├── concurrency/                        # Coroutine dispatchers and ApplicationScope DI module
    │   └── di/
    │       └── CoroutinesHiltModule        # Qualified CoroutineDispatcher providers (@IoDispatcher, @DefaultDispatcher, @ApplicationScope)
    ├── outbox-dispatcher/                  # Background sync orchestration and outbox domain logic
    │   ├── OutboxDispatcher                # Public kick() API to trigger background processing
    │   ├── data/                           
    │   │   ├── OutboxAction                # Domain model for user actions
    │   │   └── ActionState                 # Enum for action state (PENDING, SENT, FAILED)
    │   ├── worker/                         
    │   │   └── SyncWorker                  # WorkManager background orchestration worker
    │   └── di/                             
    │       └── OutboxHiltModule            # Hilt dependency injection module
    ├── network/                            # OkHttp + Retrofit
    │   ├── data/                           # Network wire models
    │   │   ├── NetworkItem                 # Network wire model for Item
    │   │   ├── NetworkItemsPage            # Network wire model for page of Items and cursor
    │   │   ├── NetworkOutboxActionRequest  # Network wire model for OutboxAction request
    │   │   └── NetworkOutboxActionResponse # Network wire model for OutboxAction response
    │   ├── client/
    │   │   ├── OkHttpClient                # OkHttp client instance
    │   │   ├── RemoteDataSource            # Interface (pure Kotlin)
    │   │   └── RetrofitAppApi              # Implementation
    │   └── di/
    │       └── NetworkHiltModule           # Hilt dependency injection & lifecycle scope
    ├── database/                           # Room, AppDatabase entity graph, and persistence tables
    │   ├── data/
    │   │   ├── AppDatabase                 # Room Database used by whole app                          
    │   │   ├── ItemEntity                  # Room table for items
    │   │   ├── ItemRemoteKeyEntity         # Room table for pagination keys
    │   │   └── OutboxActionEntity          # Room table for persistent outbox actions
    │   ├── daos/                           
    │   │   ├── FooItemEntityDao            # DAO to access ItemEntity
    │   │   ├── ItemRemoteKeyDao            # DAO to access ItemRemoteKeyEntity
    │   │   └── OutboxActionDao             # DAO for FIFO queue ordering and idempotent deletions
    │   └── di/
    │       ├── DaosModule
    │       └── DatabaseModule
    ├── ui/                                 # Shared component library for Compose UI Components
    ├── design-system/                      # Compose theme + design tokens
    └── utils/                              # utilities, extensions
```
