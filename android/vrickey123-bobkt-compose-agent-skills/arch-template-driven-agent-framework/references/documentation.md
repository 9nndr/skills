# Template-Driven Agent Framework (Architecture)

High-level architectural specification and multi-agent orchestration framework for Android and Kotlin Compose, synthesizing Microsoft Semantic Kernel and AutoGen agentic workflows with Return Zero Clean Architecture to deterministically instantiate Foo template abstractions and enforce strict token-sipping context protocols.

## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Tooling / Agent Orchestration (`com.example.fooapp.*`) |
| **Primary API** | 3 Agent Personas (`Planner`, `Scaffolder`, `Verifier`) + 6-Stage Bottom-Up Scaffolding DAG |
| **Key Collaborators** | All 22 Android skills, `assets/*Template.md` templates, Version Catalog (`libs.versions.toml`) |

## Public API & Agent Contracts

| Agent Role / Interface | Input Parameters | Output Artifacts | Execution Protocol | Description |
|:---|:---|:---|:---|:---|
| **`ArchitecturePlanner`** | Feature prompt, domain requirements, data fields | `FeatureSpec`, Module Triad DAG | Semantic Analysis & Planning | Analyzes feature requirements, verifies module boundaries, and designs the Gradle triad (`:feature:*-api`, `:feature:*-data`, `:feature:*`). |
| **`AndroidScaffolder`** | `FeatureSpec`, canonical `*Template.md` assets | Kotlin source files across triad | Deterministic Template Binding | Parameterizes `Foo` abstractions into concrete domain models, repositories, ViewModels, and Compose screens. |
| **`ArchitectureVerifier`** | Generated Kotlin source code | `ArchitectureVerificationReport` | Semantic AST Audit | Evaluates generated code against the 7 Return Zero invariants; emits PASS/FAIL verdicts and remediation diffs. |
| **`TokenSippingProtocol`** | Escalation level (0–4), target domain query | Minimal context payload | Progressive Disclosure | Enforces hierarchical context retrieval to eliminate context rot, token dilution, and cross-framework hallucinations. |

## Data Models & Token Budget

### Feature Specification Schema (`FeatureSpec`)

| Field | Type | Description |
|:---|:---|:---|
| `featureNamePascal` | `String` | PascalCase entity name for classes (e.g., `Article`, `Podcast`). |
| `featureNameKebab` | `String` | kebab-case name for Gradle modules (e.g., `article`, `podcast`). |
| `packageRoot` | `String` | Root package under which all triad sub-packages are scaffolded (`com.example.fooapp.feature.*`). |
| `fields` | `List<FieldSpec>` | Domain-specific entity fields to inject into the `*Item` model. |
| `hasRichDetail` | `Boolean` | When `true`, scaffolds Pattern 2 (`DetailInsetItem`); else Pattern 1 (`FooItemDetail`). |

### Token Budget Escalation Ladder

| Level | Scope | Context Artifact | Budget | Activation Condition |
|:---|:---|:---|:---|:---|
| **Level 0** | Metadata Discovery | `SKILL.md` frontmatter | ~50 tokens | Initial skill matching & intent routing. |
| **Level 1** | Structural Syntax | `assets/*Template.md` | ~300 – 800 tokens | Feature scaffolding & code generation. |
| **Level 2** | Interaction Flow | `assets/*.md` Mermaid | ~200 – 500 tokens | Concurrency & sequence validation. |
| **Level 3** | Invariants & Rules | `references/documentation.md` | ~1,000 – 2,500 tokens | Deep architectural review & remediation. |
| **Level 4** | External Literature | Web URLs & RFCs | Variable | Unresolved external edge cases. |

## Six-Stage Bottom-Up Scaffolding Workflow

To guarantee that generated code compiles cleanly without unresolved symbol errors, agents MUST execute feature scaffolding bottom-up starting from the lowest level:

1. **Stage 1: Core Modules (`:core:*`)**: Foundational types, database engine (`AppDatabase`), network client, and shared UI tokens. Compiles first with zero knowledge of features.
2. **Stage 2: Feature-API Module (`:feature:*-api`)**: Pure Kotlin domain entities (`Item`, `Counters`, `Actions`), repository interfaces, and use cases. Strictly zero Android SDK imports (`android.*`, Compose, Room).
3. **Stage 3: Feature-Data Module (`:feature:*-data`)**: Room entities, mappers, repository implementations (`*RepositoryImpl`), and Hilt DI modules (`@Binds`).
4. **Stage 4: Feature Module (`:feature:*`)**: UI State, ViewModels (`stateIn 5s`), stateless screens (zero internal `Scaffold`), and routes.
5. **Stage 5: App Module (`:app`)**: Route registration and nested feature NavGraph in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`, root Hilt graph composition, and root `AppScaffold`.
6. **Stage 6: Project Gradle Sync & Verification**: Module inclusion in `settings.gradle.kts` and incremental compilation check (`./gradlew assembleDebug`).

## Architectural Rules & Guardrails

1. **Template Grounding Requirement**: AI coding agents MUST NOT generate Android architecture from unconstrained memory; all output MUST be grounded in human-audited `*Template.md` assets.
2. **Strict Invariant Preservation**: Parameterizing a `Foo` template MUST preserve all architectural invariants:
   - `SharingStarted.WhileSubscribed(5_000)` in ViewModels.
   - Zero `android.*` imports in `:feature:*-api` modules.
   - Atomic `@Transaction` outbox queueing in repository implementations.
   - Zero nested `Scaffold` composables in feature screens.
   - Every new feature UI module has a NavGraph entry in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`.
3. **Bottom-Up Compilation Invariant**: Scaffolding and compilation MUST proceed in bottom-up DAG order (Core $\rightarrow$ Feature-API $\rightarrow$ Feature-Data $\rightarrow$ Feature UI $\rightarrow$ App $\rightarrow$ Gradle Sync). Higher layers must never be generated before their low-level type dependencies exist.
4. **Deterministic Identifier Mapping**: All identifier transformations MUST adhere to strict case mapping (`PascalCase`, `camelCase`, `kebab-case`, `snake_case`) without spelling or plurality drift.
5. **Context Pruning & Anti-Rot Rule**: Agents MUST NOT load all 22 skills into a single prompt. Context MUST be fetched hierarchically according to the Token Sipping Protocol.
6. **Quality Gate Requirement**: Generated feature code MUST pass the `ArchitectureVerifier` audit across all 9 invariants (including Rule 8 AppNavHost NavGraph registration and Rule 9 AppDatabase database name customization) before being presented to the user or staged in version control.
7. **Pattern 2 Dedicated Detail Enforcement**: Agents MUST default to Pattern 1 (Shared Item Model) for all general feature prompts. Pattern 2 dedicated detail templates MUST ONLY be selected when the prompt explicitly requests a `"dedicated 'detail' model"`.

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
|:---|:---|:---|
| **Top-Down / Inverted Scaffolding** | Generating UI screens or ViewModels first references undefined domain models, causing cascading unresolved symbol failures. | Execute generation strictly in bottom-up DAG order: Core $\rightarrow$ Feature-API $\rightarrow$ Feature-Data $\rightarrow$ Feature UI $\rightarrow$ App $\rightarrow$ Gradle Sync. |
| **Monolithic Context Dumping** | Ingesting all skills simultaneously triggers context rot, token budget exhaustion, and cross-framework hallucinations. | Enforce the Token Sipping Protocol: query lightweight `SKILL.md` triggers and sip only required `assets/*Template.md` files. |
| **Unconstrained Hallucinated Generation** | Prompting an LLM to generate Android architecture from scratch produces leaky abstractions and obsolete APIs. | Ground all generation in human-approved `Foo` template abstractions. |
| **Unprompted Pattern 2 Scaffolding** | Generating separate detail models, inset hierarchies, and duplicate repositories introduces unnecessary complexity when a single shared model suffices. | Enforce Pattern 1 as default; only activate Pattern 2 when the prompt explicitly requests a `"dedicated 'detail' model"`. |
| **Nested Screen Scaffolds** | Placing an internal `Scaffold` in a feature screen duplicates bottom bars and breaks root state restoration. | Delegate top bars, bottom bars, and navigation to the root `AppNav` scaffold. |
| **Domain Framework Pollution** | Allowing Room annotations or Android SDK classes into the domain module destroys domain purity and hampers JVM testing. | Restrict `:feature:*-api` to pure Kotlin standard library and Coroutines. |
| **Bypassing Verification Gate** | Accepting generated code without automated invariant auditing allows subtle threading or lifecycle bugs to reach production. | Require `ArchitectureVerifier` PASS status before code acceptance. |
| **Orphan Feature UI Modules** | Omitting a feature UI module's NavGraph entry from `AppNavHost` leaves screens unreachable. | Verify and register every feature UI module as a nested NavGraph in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`. |
| **Unreplaced Database Name Placeholder** | Retaining the `"fooApp-appdatabase.db"` placeholder causes multi-app SQLite collisions and breaks production branding. | Replace `"fooApp"` with consuming project's app name in `AppDatabaseHiltModule` (e.g. `"${appName}-appdatabase.db"`). |

## Implementation Patterns & Templates

- [flowchart_six_stage_compilation_workflow.md](../assets/flowchart_six_stage_compilation_workflow.md) - Mermaid flowchart of the Six-Stage Bottom-Up Compilation DAG.
- [AgentOrchestrationWorkflow.md](../assets/AgentOrchestrationWorkflow.md) - Mermaid sequence and flow diagrams of the agent orchestration pipeline.
- [FeatureScaffoldingPromptTemplate.md](../assets/FeatureScaffoldingPromptTemplate.md) - Parameterized prompt template for the Scaffolder Agent.
- [ArchitectureVerificationPromptTemplate.md](../assets/ArchitectureVerificationPromptTemplate.md) - Verification prompt template for the Architecture Verifier Agent.
- [SemanticKernelSkillConfigTemplate.md](../assets/SemanticKernelSkillConfigTemplate.md) - Semantic Kernel and AutoGen configuration schemas.

## References

- [arch-mobile-system-design](../../arch-mobile-system-design/references/documentation.md) - Top-level 6-layer mobile system design and sequence traces.
- [arch-multi-module-project-structure](../../arch-multi-module-project-structure/references/documentation.md) - Gradle feature triads and ABI isolation rules.
- [data-repository](../../data-repository/references/documentation.md) - Single source of truth and two-tier caching architecture.
- [ui-screen](../../ui-screen/references/documentation.md) - Jetpack Compose screen implementation and state hoisting.

## Documentation Web Links

- [Microsoft DevBlogs: Context-Driven Development (Govind Kamtamneni)](https://devblogs.microsoft.com/all-things-azure/context-driven-development-agent-skills-for-microsoft-foundry-and-azure/)
- [Microsoft Skills Repository (Agent Skills)](https://github.com/microsoft/skills)
- [Microsoft AutoGen Multi-Agent Framework](https://microsoft.github.io/autogen/)
- [Microsoft Semantic Kernel Documentation](https://learn.microsoft.com/en-us/semantic-kernel/)
- [Return Zero Android App Template](https://returnzero.dev/study/mobile/design/android-app-template)
- [agentskills.io Specification](https://agentskills.io/home)

## Dependencies

```toml
# CLI & Tooling Requirements for Agent Orchestration
[tooling]
python = ">=3.10"
agentskills-spec = "1.0.0"
gradle = ">=8.5"
agp = ">=8.4.0"
kotlin = ">=2.0.0"
```
