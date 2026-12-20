```mermaid
flowchart TD
    %% =========================================================================
    %% 5-LAYER ANDROID TEST PYRAMID (RETURN ZERO ARCHITECTURE)
    %% =========================================================================

    subgraph L5 ["Layer 5: End-to-End Instrumentation Integration Tests • Seconds / Test"]
        direction TB
        L5_Env["Environment: Real Device or Emulator (Gradle Managed Devices) • src/androidTest"]
        L5_Tools["Tools: androidx.test, createAndroidComposeRule<MainActivity>, Hilt @TestInstallIn"]
        L5_Target["Verified: End-to-end user navigation flows, full system assembly, Android Test Orchestrator hermeticity"]
        L5_Env --- L5_Tools --- L5_Target
    end

    subgraph L4 ["Layer 4: Compose UI & Screenshot Tests • 100 - 500 ms / Test"]
        direction TB
        L4_Env["Environment: Device / Emulator • src/androidTest"]
        L4_Tools["Tools: createComposeRule(), Official Compose Screenshot Testing (android skills add testing-setup)"]
        L4_Target["Verified: Compose rendering, theme parity, semantics tree node clicks, screenshot testsuites"]
        L4_Env --- L4_Tools --- L4_Target
    end

    subgraph L3 ["Layer 3: Robolectric Local Storage Tests • 50 - 200 ms / Test"]
        direction TB
        L3_Env["Environment: JVM with Shadowed Android Framework (API 34) • src/test"]
        L3_Tools["Tools: @RunWith(AndroidJUnit4::class), in-memory Room SQLite DB, WorkManagerTestInitHelper"]
        L3_Target["Verified: Room DAOs, SharedPreferences, SQLite migrations, WorkManager outbox sync execution"]
        L3_Env --- L3_Tools --- L3_Target
    end

    subgraph L2 ["Layer 2: ViewModel & Coroutine State Tests • < 50 ms / Test"]
        direction TB
        L2_Env["Environment: Plain JVM • src/test"]
        L2_Tools["Tools: kotlinx-coroutines-test (runTest, backgroundScope), MainDispatcherRule, Fake Repository"]
        L2_Target["Verified: StateFlow<UiState> emission, WhileSubscribed(5_000) debounce/cancellation, LCE transitions"]
        L2_Env --- L2_Tools --- L2_Target
    end

    subgraph L1 ["Layer 1: Pure JVM Unit Tests • < 10 ms / Test (Shift-Left Core)"]
        direction TB
        L1_Env["Environment: Plain JVM (Zero Android SDK Dependencies) • src/test"]
        L1_Tools["Tools: JUnit 4, Truth / AssertK, pure Kotlin test doubles"]
        L1_Target["Verified: UseCase business rules, validation bounds, Three-Model mappers (Network <-> Entity <-> Domain)"]
        L1_Env --- L1_Tools --- L1_Target
    end

    %% =========================================================================
    %% PYRAMID HIERARCHY & SHIFT-LEFT COST LADDER
    %% =========================================================================
    L1 ==>|"Shift-Left: Cheapest, Fastest (~70% of suite)"| L2
    L2 ==>|"State Machines & Flows (~15% of suite)"| L3
    L3 ==>|"Shadowed Android Framework (~10% of suite)"| L4
    L4 ==>|"Visual Regression & Semantics (~4% of suite)"| L5
    L5 -.->|"Most Expensive, Device-Bound (~1% of suite)"| L5_Env

    %% =========================================================================
    %% STYLING
    %% =========================================================================
    style L1 fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    style L2 fill:#E0F2F1,stroke:#00897B,stroke-width:2px,color:#004D40
    style L3 fill:#FFF8E1,stroke:#FFA000,stroke-width:2px,color:#E65100
    style L4 fill:#F3E5F5,stroke:#8E24AA,stroke-width:2px,color:#4A148C
    style L5 fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
```
