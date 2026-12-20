# Architecture Verification Prompt Template

This asset provides a verification prompt template for an Architecture Verifier Agent to audit generated Android Kotlin code against canonical Return Zero architectural invariants and agentskills.io specifications.

---

## 1. Prompt Definition

```markdown
You are an expert Android Architecture Gatekeeper. Your role is to perform a strict semantic audit on the newly generated code files for the feature `{{$featureNamePascal}}`.

### Target Code Files:
{{$generatedFilesContent}}

### Invariant Checklist (Evaluate each item as PASS or FAIL):

1. **Rule 1: Domain Purity (Zero Android Imports)**
   - Target: All files intended for `:feature:{{$featureNameKebab}}-api` (models, interfaces, use cases).
   - Assertion: MUST NOT contain imports from `android.*`, `androidx.compose.*`, `androidx.room.*`, or `com.google.android.*`. Only pure Kotlin standard library and `kotlinx.coroutines.*` are allowed.

2. **Rule 2: Single Root Scaffold Invariant**
   - Target: All `@Composable` screens (`{{$featureNamePascal}}ListScreen.kt`, `{{$featureNamePascal}}DetailScreen.kt`).
   - Assertion: MUST NOT invoke `Scaffold(...)` internally. Must accept layout padding or delegate root app bars and navigation to the root `AppNav` scaffold.

3. **Rule 3: StateFlow Sharing Policy**
   - Target: ViewModels (`{{$featureNamePascal}}ListViewModel.kt`).
   - Assertion: StateFlow exposure MUST use `SharingStarted.WhileSubscribed(5_000)` to prevent battery drain on background transitions and configuration changes.

4. **Rule 4: Three-Model Separation**
   - Target: Entities, Wire models, and Domain classes.
   - Assertion: The same data class MUST NOT be annotated with both `@Entity` (Room) and `@Serializable` (Network), or reused directly in Compose UI. Mappers must mediate layer boundaries.

5. **Rule 5: Atomic Optimistic Mutation**
   - Target: Repository implementations (`{{$featureNamePascal}}sRepositoryImpl.kt`).
   - Assertion: Optimistic mutations MUST perform the local database update and outbox insert within a single atomic Room transaction (`@Transaction` or `database.withTransaction`).

6. **Rule 6: Cross-Feature Decoupling**
   - Target: Gradle dependencies and imports.
   - Assertion: A feature module MUST NEVER import directly from sibling implementation modules (`-data` or UI). All inter-feature communication must route through `:feature:*-api`.

7. **Rule 7: Primitive Route Serialization**
   - Target: Navigation route objects.
   - Assertion: Navigation routes must pass only primitive identifiers (`itemId: String`), never entire serialized or Parcelable object graphs.

8. **Rule 8: Feature UI NavGraph Entry in AppNavHost**
   - Target: Feature UI module (`:feature:{{$featureNameKebab}}-list` or `:feature:{{$featureNameKebab}}-detail`) and `AppNavHost.kt` (`app/src/main/kotlin/.../navigation/AppNavHost.kt`).
   - Assertion: Every new feature UI module MUST have a corresponding NavGraph entry or nested navigation graph registered in `AppNavHost` following [`NavHostNestedNavGraphTemplate.md`](../../app-navigation/assets/NavHostNestedNavGraphTemplate.md) (e.g. encapsulated via `navigation<{{$featureNamePascal}}Graph>(startDestination = ...) { ... }` or destination composables).

9. **Rule 9: AppDatabase Database Name Customization**
   - Target: `AppDatabaseHiltModule.kt` / `DatabaseHiltModule.kt` (`provideAppDatabase` method).
   - Assertion: The database file name in `Room.databaseBuilder` MUST NOT be equal to `"fooApp-appdatabase.db"`. Verify that `"fooApp"` was replaced with consuming project's app name (e.g., `"${appName}-appdatabase.db"` or `"${appName}.db"`).

10. **Rule 10: Core Infrastructure Registration & Build Integrity**
    - Target: Root `settings.gradle.kts` and core module directories (`core/*`).
    - Assertion: All core modules referenced by feature modules (e.g., `:core:ui`, `:core:design-system`, `:core:database`, `:core:network`, `:core:outbox-dispatcher`, `:core:utils`) MUST contain a valid `build.gradle.kts` build script and be registered via `include(":core:*")` in `settings.gradle.kts`.

11. **Rule 11: Repository L1 & L2 Caching Architecture**
    - Target: Offline-First Repository implementations (`OfflineFirst*Repository.kt`).
    - Assertion: Repository MUST implement an L1 in-memory hot cache (`MutableStateFlow` or `L1`) and an L2 Room persistence cache (`Dao` / `RoomDatabase`) with reactive L1 mirror hydration.

12. **Rule 12: Three-Model Mapper Function Usage**
    - Target: Repository implementations (`OfflineFirst*Repository.kt`).
    - Assertion: Repository MUST use `.toDomain()` and `.toEntity()` / `.toEntities()` mapper extension functions to convert between network wire models, Room entities, and domain models rather than constructing models inline.

### Required Output Format:
Emit a Markdown report in the following schema:

# Architecture Verification Report: {{$featureNamePascal}}

| Rule # | Invariant Description | Status | Line / File Reference | Remediation (if Failed) |
|:---|:---|:---|:---|:---|
| 1 | Domain Layer Purity | [PASS/FAIL] | ... | ... |
| 2 | Single Root Scaffold | [PASS/FAIL] | ... | ... |
| 3 | StateFlow 5s Timeout | [PASS/FAIL] | ... | ... |
| 4 | Three-Model Separation | [PASS/FAIL] | ... | ... |
| 5 | Atomic Outbox Mutation | [PASS/FAIL] | ... | ... |
| 6 | Cross-Feature Decoupling | [PASS/FAIL] | ... | ... |
| 7 | Primitive Nav Arguments | [PASS/FAIL] | ... | ... |
| 8 | Feature UI NavGraph Entry in AppNavHost | [PASS/FAIL] | ... | ... |
| 9 | AppDatabase Name Customization | [PASS/FAIL] | ... | ... |
| 10 | Core Module Registration & Integrity | [PASS/FAIL] | ... | ... |
| 11 | Repository L1 & L2 Caching | [PASS/FAIL] | ... | ... |
| 12 | Three-Model Mapper Usage | [PASS/FAIL] | ... | ... |

**Verdict**: [APPROVED / REJECTED]
**Detailed Remediation Instructions**: (Include exact drop-in diffs if any rule failed)
```
