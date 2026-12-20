# Agent Orchestration Workflow (Mermaid)

This document visualizes the multi-agent template-driven orchestration pipeline for scaffolding modern Android features, aligning Microsoft Semantic Kernel / AutoGen workflows with Return Zero Clean Architecture and the agentskills.io specification.

---

## 1. Six-Stage Bottom-Up Compilation & Scaffolding Pipeline

In modern multi-module Android architectures, **code generation MUST proceed bottom-up from the lowest foundational layers to the top composition root**. This ensures that every layer only references types and symbols that already exist, preventing cascading unresolved symbol compilation errors and guaranteeing Clean Architecture dependency inversion:

```mermaid
flowchart TD
    User(["Developer / User Prompt<br/>(e.g., 'Scaffold Article Feature')"]) --> Planner["Planner Agent<br/>(Calculates Module Triad & Compilation DAG)"]

    subgraph Context_Layer["Progressive Disclosure & Token Sipping"]
        Planner -.->|1. Reads SKILL.md| SkillRegistry["Skill Registry (SKILL.md)"]
        Planner -.->|2. Selects Templates| AssetTemplates["Foo Templates (assets/*Template.md)"]
    end

    Planner -->|Dispatches Bottom-Up Stages| Scaffolder["Scaffolder Agent<br/>(Instantiates Layers Bottom-Up)"]

    subgraph Stage1 ["Stage 1: Core Modules (:core:*)"]
        CoreInfra[":core:concurrency, :core:database, :core:network, :core:ui"]
    end

    subgraph Stage2 ["Stage 2: Feature-API Module (:feature:*-api)"]
        API_Models["Domain Models (ArticleItem, ArticleCounters, ArticleActions)"]
        API_Repo["Repository Interface (ArticlesRepository)"]
        API_UC["UseCases (GetArticlesUseCase, PerformArticleActionUseCase)"]
        API_Build["build.gradle.kts (Pure JVM / Zero Android Imports)"]
    end

    subgraph Stage3 ["Stage 3: Feature-Data Module (:feature:*-data)"]
        DATA_Entity["Local Room Entity (ArticleItemEntity)"]
        DATA_RepoImpl["Repository Implementation (ArticlesRepositoryImpl)"]
        DATA_Mapper["Three-Model Mappers (ArticleItemMapper)"]
        DATA_DI["Hilt Module (ArticlesRepositoryHiltModule)"]
        DATA_Build["build.gradle.kts (Depends on :feature:*-api, :core:database, :core:network)"]
    end

    subgraph Stage4 ["Stage 4: Feature Module (:feature:*)"]
        UI_State["UI State (ArticleListUiState)"]
        UI_VM["ViewModel (ArticleListViewModel - WhileSubscribed 5s)"]
        UI_Screen["Stateless Screen & Route (ArticleListScreen, ArticleListRoute)"]
        UI_Card["Card Component (ArticleListItemCard)"]
        UI_Build["build.gradle.kts (Depends on :feature:*-api, :core:ui)"]
    end

    subgraph Stage5 ["Stage 5: App Module (:app)"]
        APP_Nav["Navigation Graph (ArticleNavGraph -> AppNavHost)"]
        APP_DI["Root Hilt Assembly (AppHiltModule)"]
        APP_Scaffold["Root AppScaffold & Top/Bottom Bar Hosting"]
    end

    subgraph Stage6 ["Stage 6: Project Gradle Sync & Build Verification"]
        SYNC_Settings["settings.gradle.kts Module Inclusion"]
        SYNC_Compile["Sequential DAG Build & Verification (./gradlew assembleDebug)"]
    end

    %% Scaffolding execution order
    Scaffolder --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6

    %% Quality Verification Gate
    Stage6 --> Verifier["Architecture Verifier Agent<br/>(Audits Code against 7 Invariant Guardrails)"]
    Verifier --> QualityGate{"Passes All 7<br/>Architectural<br/>Invariants?"}

    QualityGate -- "Yes (Approved)" --> FinalOutput(["Verified Production Code<br/>(Ready for Gradle Build & Tests)"])
    QualityGate -- "No (Violations Detected)" --> Remediation["Remediation Feedback<br/>(Self-Correction Loop)"]
    Remediation --> Scaffolder
```

---

## 2. Multi-Agent Sequence Interaction Trace

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer / Prompt
    participant Plan as Planner Agent
    participant Reg as Skill Registry
    participant Scaff as Scaffolder Agent
    participant Verif as Verifier Agent
    participant Build as Gradle / File System

    Dev->>Plan: "Add Bookmark feature with offline sync and like action"
    Note over Plan: Analyzes requirements & establishes bottom-up compilation DAG
    Plan->>Reg: Query SKILL.md (core-database, domain-usecase, data-repository, ui-viewmodel, ui-screen)
    Reg-->>Plan: Return template paths & architectural rules
    Plan->>Scaff: Dispatch Bottom-Up Scaffolding Plan (Feature: Bookmark)

    %% Stage 1: Core Modules
    rect rgb(240, 248, 255)
    Note over Scaff,Build: Stage 1: Verify & Bind Core Modules (:core:*)
    Scaff->>Build: Verify core primitives (:core:model, :core:database, :core:network, :core:ui)
    end

    %% Stage 2: Feature-API Module
    rect rgb(245, 255, 250)
    Note over Scaff,Build: Stage 2: Feature-API Module (:feature:bookmark-api)
    Scaff->>Build: Write BookmarkItem.kt, BookmarkCounters.kt (Pure Kotlin domain)
    Scaff->>Build: Write BookmarksRepository.kt (Domain interface)
    Scaff->>Build: Write GetBookmarksUseCase.kt, PerformBookmarkActionUseCase.kt
    Scaff->>Build: Write :feature:bookmark-api/build.gradle.kts
    Scaff->>Verif: Audit Stage 2 (Verify Zero Android SDK imports)
    Verif-->>Scaff: Stage 2 PASS
    end

    %% Stage 3: Feature-Data Module
    rect rgb(255, 250, 240)
    Note over Scaff,Build: Stage 3: Feature-Data Module (:feature:bookmark-data)
    Scaff->>Build: Write BookmarkItemEntity.kt (Room SQLite schema)
    Scaff->>Build: Write BookmarkItemMapper.kt (Three-Model Mappers)
    Scaff->>Build: Write BookmarksRepositoryImpl.kt (L1 StateFlow + L2 Room + Outbox)
    Scaff->>Build: Write BookmarksRepositoryHiltModule.kt (Hilt @Binds)
    Scaff->>Build: Write :feature:bookmark-data/build.gradle.kts (Depends on -api)
    Scaff->>Verif: Audit Stage 3 (Verify atomic @Transaction outbox)
    Verif-->>Scaff: Stage 3 PASS
    end

    %% Stage 4: Feature Module
    rect rgb(255, 245, 245)
    Note over Scaff,Build: Stage 4: Feature Module (:feature:bookmark)
    Scaff->>Build: Write BookmarkListUiState.kt (LCE State)
    Scaff->>Build: Write BookmarkListViewModel.kt (stateIn 5_000, consumes UseCases)
    Scaff->>Build: Write BookmarkListScreen.kt (Stateless screen, zero internal Scaffold)
    Scaff->>Build: Write BookmarkListRoute.kt (Stateful navigation entry)
    Scaff->>Build: Write :feature:bookmark/build.gradle.kts (Depends on -api, NOT -data)
    Scaff->>Verif: Audit Stage 4 (Verify WhileSubscribed 5s, single root scaffold)
    Verif-->>Scaff: Stage 4 PASS
    end

    %% Stage 5: App Module
    rect rgb(250, 240, 255)
    Note over Scaff,Build: Stage 5: App Module Integration (:app)
    Scaff->>Build: Register BookmarkNavGraph in AppNavHost.kt
    Scaff->>Build: Update :app/build.gradle.kts (Add :feature:bookmark and :feature:bookmark-data)
    end

    %% Stage 6: Project Gradle Sync
    rect rgb(240, 255, 255)
    Note over Scaff,Build: Stage 6: Project Gradle Sync & Verification
    Scaff->>Build: Configure root Gradle (enable TYPESAFE_PROJECT_ACCESSORS in settings.gradle.kts, plugins apply false in root build.gradle.kts, libs.versions.toml)
    Scaff->>Build: Register modules in settings.gradle.kts
    Scaff->>Build: Execute Gradle Sync & DAG Compile Check
    Build-->>Verif: Compilation successful (0 errors)
    end

    Verif-->>Dev: "Feature 'Bookmark' scaffolded bottom-up and verified across all 6 stages."
```

---

## 3. Why Bottom-Up Scaffolding is Structurally Mandatory

Attempting top-down generation (e.g., writing the Screen or ViewModel first) violates compilation physics in typed, modular languages:

1. **Symbol Availability**: A `ViewModel` cannot compile without its `UseCase` or `Repository` interface; a `RepositoryImpl` cannot compile without its domain `Item` and Room `Entity`; the UI cannot compile without its `UiState`. Generating bottom-up guarantees every imported type exists when its consumer is written.
2. **Clean Architecture Inversion**: Bottom-up construction reinforces that the domain (`-api`) is the central contract. The data layer and the UI layer independently point inward toward `-api`.
3. **Hermetic Stage Verification**: The `ArchitectureVerifier` can validate each layer in isolation as soon as it is generated, catching boundary violations (such as `android.*` imports in `-api`) before downstream consumers are created.
4. **Deterministic Gradle Sync**: Adding modules to `settings.gradle.kts` and resolving dependencies in order ensures Gradle can configure the dependency resolution graph cleanly.

---

## 4. Token Sipping Escalation Ladder

```mermaid
flowchart LR
    L0["Level 0: Metadata<br/>SKILL.md frontmatter<br/>(~50 tokens)"] --> L1["Level 1: Templates<br/>assets/*Template.md<br/>(~300-800 tokens)"]
    L1 --> L2["Level 2: Sequence Flows<br/>assets/*.md Mermaid<br/>(~200-500 tokens)"]
    L2 --> L3["Level 3: Component Specs<br/>references/documentation.md<br/>(~1,000-2,500 tokens)"]
    L3 --> L4["Level 4: Deep Dives & Web<br/>External Web / RFCs<br/>(On-demand fallback)"]
```
