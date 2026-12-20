```mermaid
flowchart TD
    %% =========================================================================
    %% STAGE 1: CORE MODULES
    %% =========================================================================
    subgraph Stage1 ["Stage 1: Core Modules (:core:*) • Scaffolds & Compiles 1st"]
        direction TB
        C_Model[":core:utils\n(RootError, DataError, Result)"]
        C_DB[":core:database\n(AppDatabase, OutboxActionDao, DatabaseHiltModule)"]
        C_Net[":core:network\n(RemoteDataSource, NetworkObserver, safeNetworkCall)"]
        C_Outbox[":core:outbox-dispatcher\n(OutboxDispatcher, SyncWorker)"]
        C_UI[":core:ui / :core:design-system\n(Material3 Tokens, EngagementRow, OfflineBanner)"]
    end

    %% =========================================================================
    %% STAGE 2: FEATURE-API MODULE
    %% =========================================================================
    subgraph Stage2 ["Stage 2: Feature-API Module (:feature:*-api) • Compiles 2nd"]
        direction TB
        A_Models["Domain Models\n(FooItem, FooCounters, FooActions, Comment)"]
        A_Repo["Repository Interface\n(FooItemsRepository • pure Kotlin)"]
        A_UC["Domain UseCases\n(GetFooItemsUseCase, PerformFooActionUseCase)"]
        A_Build["build.gradle.kts\n(kotlin-jvm, javax.inject, coroutines)"]
        A_Models --- A_Repo --- A_UC
    end

    %% =========================================================================
    %% STAGE 3: FEATURE-DATA MODULE
    %% =========================================================================
    subgraph Stage3 ["Stage 3: Feature-Data Module (:feature:*-data) • Compiles 3rd"]
        direction TB
        D_Entity["Room SQLite Entity\n(FooItemEntity)"]
        D_Mapper["Three-Model Mappers\n(FooItemMapper: Wire <-> Entity <-> Domain)"]
        D_RepoImpl["Repository Implementation\n(OfflineFirstFooItemsRepository: L1 StateFlow + L2 Room)"]
        D_Hilt["Hilt DI Module\n(FooItemsRepositoryHiltModule @Binds)"]
        D_Build["build.gradle.kts\n(android-library, room, retrofit, hilt)"]
        D_Entity --- D_Mapper --- D_RepoImpl --- D_Hilt
    end

    %% =========================================================================
    %% STAGE 4: FEATURE UI MODULE
    %% =========================================================================
    subgraph Stage4 ["Stage 4: Feature Module (:feature:*) • Compiles 4th"]
        direction TB
        U_State["UI State\n(FooListUiState • Sealed LCE)"]
        U_VM["Hilt ViewModel\n(FooListViewModel • WhileSubscribed 5s)"]
        U_Screen["Stateless Screen & Route\n(FooListScreen, FooListRoute)"]
        U_Card["Card Component\n(FooListItemCard)"]
        U_Build["build.gradle.kts\n(android-library, compose, lifecycle, hilt)"]
        U_State --- U_VM --- U_Screen --- U_Card
    end

    %% =========================================================================
    %% STAGE 5: APP MODULE
    %% =========================================================================
    subgraph Stage5 ["Stage 5: App Module (:app) • Compiles 5th"]
        direction TB
        APP_Nav["Navigation Graph Integration\n(FooNavGraph in AppNavHost)"]
        APP_Root["App Root & Scaffold\n(MainActivity, AppScaffold, Top/Bottom Bars)"]
        APP_DI["Root Hilt Composition\n(ApplicationComponent Wiring)"]
        APP_Nav --- APP_Root --- APP_DI
    end

    %% =========================================================================
    %% STAGE 6: GRADLE SYNC & VERIFICATION
    %% =========================================================================
    subgraph Stage6 ["Stage 6: Project Gradle Sync & Verification • Executes 6th"]
        direction TB
        SYNC_Settings["settings.gradle.kts\ninclude(':feature:*-api', ':feature:*-data', ':feature:*')"]
        SYNC_Build["Sequential DAG Compile Verification\n1. compileKotlin (-api)\n2. compileDebugKotlin (-data)\n3. compileDebugKotlin (UI)\n4. assembleDebug (:app)"]
        SYNC_Settings --> SYNC_Build
    end

    %% =========================================================================
    %% DEPENDENCY & COMPILATION FLOW ARROWS
    %% =========================================================================
    Stage1 ==>|"1. Foundational Types & Engines"| Stage2
    Stage2 ==>|"2. Pure Domain Contracts"| Stage3
    Stage2 ==>|"3. Pure Domain Contracts"| Stage4
    Stage1 -.->|"DB & Network Engines"| Stage3
    Stage1 -.->|"Shared UI & Tokens"| Stage4
    Stage3 ==>|"4. Data Implementations"| Stage5
    Stage4 ==>|"5. Presentation UI"| Stage5
    Stage1 -.->|"Root Hosting"| Stage5
    Stage5 ==>|"6. Project Registration & Verification"| Stage6

    %% =========================================================================
    %% STYLING
    %% =========================================================================
    style Stage1 fill:#FFF8E1,stroke:#FFA000,stroke-width:2px,color:#E65100
    style Stage2 fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    style Stage3 fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    style Stage4 fill:#F3E5F5,stroke:#8E24AA,stroke-width:2px,color:#4A148C
    style Stage5 fill:#FCE4EC,stroke:#D81B60,stroke-width:2px,color:#880E4F
    style Stage6 fill:#E0F2F1,stroke:#00897B,stroke-width:2px,color:#004D40
```
