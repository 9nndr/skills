# Project Documentation & Architecture Guide

Welcome to the **bobkt-compose-agent-skills** library — an experimental, template-driven AI agent skill repository for modern Android and Kotlin Multiplatform applications.

This repository strictly aligns with the [agentskills.io](https://agentskills.io/home) specification and the canonical [Return Zero Android App Template](https://returnzero.dev/study/mobile/design/android-app-template) (Phases 01–03, Deep Dives 1–8). See the [Project Roadmap](assets/TODO.md) and [Changelog](assets/CHANGELOG.md) for current implementation status and milestones.

---

## 1. Project Rules & Conventions

### agentskills.io Specification
* Follow the [agentskills.io](https://agentskills.io/home) specification and directory layout defined in [`README.md`](README.md):
```
my-skill/
├── SKILL.md          # Required: metadata + instructions
├── scripts/          # Optional: executable code
├── references/       # Optional: documentation
├── assets/           # Optional: templates, resources
└── ...               # Any additional files or directories
```
* Every skill folder must contain a required `SKILL.md` with standard YAML frontmatter (`name`, `description`).

### Asset Templates (`*Template.md`)
* **Mandatory Suffix**: Every code template located within an `assets/` subdirectory must end with the `Template.md` suffix.
  * Examples: `FooItemTemplate.md`, `OfflineFirstFooItemsRepositoryTemplate.md`, `FooListScreenTemplate.md`, `FooItemRemoteMediatorTemplate.md`, `EmptyStateTemplate.md`.
* **Rationale**: Distinguishes executable, human-approved code templates from static references, diagrams, and documentation.

### Token Sipping Protocol
To minimize LLM token consumption and maximize precision, AI agents must query information in strict ascending hierarchy:
```
Skill (SKILL.md) 
  ➔ Approved Code Template (assets/*Template.md) 
    ➔ Mermaid Sequence Diagram (assets/*.md) 
      ➔ Reference Documentation (references/documentation.md) 
        ➔ Pre-Approved Documentation Websites 
          ➔ Open Internet Search
```

---

## 2. Skill Library Inventory (23 Skills)

| Skill Directory | Layer | Description |
| :--- | :--- | :--- |
| [`arch-template-driven-agent-framework`](arch-template-driven-agent-framework/SKILL.md) | Architecture | Multi-agent orchestration, Foo template parameterization, and context minimization. |
| [`arch-mobile-system-design`](arch-mobile-system-design/SKILL.md) | Architecture | Top-level 6-layer mobile system design and happy-path sequence diagrams. |
| [`arch-mobile-client-unidirectional-data-flow`](arch-mobile-client-unidirectional-data-flow/SKILL.md) | Architecture | Unidirectional Data Flow (UDF) contracts, immutability, and event hoisting. |
| [`arch-multi-module-project-structure`](arch-multi-module-project-structure/SKILL.md) | Architecture | Multi-module Gradle configuration, feature isolation, and dependency graphs. |
| [`arch-hilt-dependency-injection`](arch-hilt-dependency-injection/SKILL.md) | Architecture | Compile-time dependency injection, `@Binds` modules, and qualified dispatchers. |
| [`arch-error-handling`](arch-error-handling/SKILL.md) | Architecture | 3-tier error architecture (network retry, repository domain mapping, UI banner). |
| [`api-rest`](api-rest/SKILL.md) | Network / API | RESTful OpenAPI specs, opaque cursors, idempotency keys, and cURL samples. |
| [`app-navigation`](app-navigation/SKILL.md) | Presentation | Type-safe Navigation Compose, bottom-bar state restoration, and SavedStateHandle. |
| [`ui-screen`](ui-screen/SKILL.md) | Presentation | Stateless Compose screens, LazyColumn stable keys, and previews. |
| [`ui-viewmodel`](ui-viewmodel/SKILL.md) | Presentation | Jetpack ViewModels, `stateIn(5_000)` StateFlow, and `NetworkObserver`. |
| [`core-design-system`](core-design-system/SKILL.md) | Presentation | Material 3 `AppTheme`, dark/light `ColorScheme` tokens, and Compose UI theme tests. |
| [`core-ui`](core-ui/SKILL.md) | Presentation | Shared reusable UI components (`OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow`). |
| [`ui-coil-asyncimage`](ui-coil-asyncimage/SKILL.md) | Presentation | Zero-CLS `AsyncImage` rendering with reserved aspect ratios. |
| [`domain-usecase`](domain-usecase/SKILL.md) | Domain | Pure Kotlin single-responsibility interactors with `operator fun invoke`. |
| [`data-model`](data-model/SKILL.md) | Domain | Immutable domain entities (`FooItem`, `FooItemDetail`, `FooCounters`, `FooActions`, `OutboxAction`). |
| [`data-repository`](data-repository/SKILL.md) | Data | Single source of truth repository, L1/L2 cache ladder, and Paging 3 mediator (`FooItemsRepository`). |
| [`core-database-item-dao`](core-database-item-dao/SKILL.md) | Local Storage | Room L2 item cache, reactive cold Flows, `@UpsertAll`, and PagingSource. |
| [`core-database-outbox-dao`](core-database-outbox-dao/SKILL.md) | Local Storage | Durable SQLite mutation queue with FIFO ordering and idempotency keys. |
| [`data-coil-image-loader`](data-coil-image-loader/SKILL.md) | Local Storage | Singleton Coil ImageLoader, memory/disk cache bounds, and trim memory listener. |
| [`core-network`](core-network/SKILL.md) | Network | OkHttp interceptors with jittered exponential backoff and Retrofit client. |
| [`core-outbox-dispatcher`](core-outbox-dispatcher/SKILL.md) | Network | WorkManager background queue draining and FCM silent push sync triggers. |
| [`core-utils`](core-utils/SKILL.md) | Infrastructure | Typed `RootError`, `DataError`, and custom `Result<D, E>` primitives. |

---

## 3. Template-Driven Architecture & "Foo" Abstractions

### Inspiration & Origins: Mobile Platform Engineering at Scale
The architecture of this repository stems directly from real-world mobile platform engineering on white-label news and content applications. In white-label mobile ecosystems, once core design patterns, architectural tiers, and design systems are established, the entire application stack resolves into **repeatable, parameterized abstractions**:

* **Architectural Layer Abstractions**: 
  - **Screen**: Stateful route coordinator paired with a pure, stateless Compose UI function.
  - **ViewModel**: Single source of UI state via `StateFlow` (`stateIn(5_000)`), integrating navigation args from `SavedStateHandle` and reacting to `NetworkObserver`.
  - **Repository**: Single source of truth (SSOT) managing a multi-tier cache ladder (L1 in-memory `StateFlow`, L2 Room SQLite disk persistence, and background network refresh) alongside transactional mutation queues.
* **Data & Domain Model Abstractions**:
  - **UiState**: Structured, immutable state representation (`Loading`, `Success`, `Empty`, `Error`).
  - **Item / Detail**: Domain entity abstractions (`FooItem`, `FooDetail`) encapsulating identifiers, rich content insets, atomic counters, and user action states.
  - **OutboxAction**: Transactional, durable mutation payloads preserving offline operations in SQLite.
* **Component Abstractions**:
  - **Core UI**: Standardized card components (`FooListItemCard`), engagement rows (`EngagementRow`), offline connectivity banners (`OfflineBanner`), and empty/error states (`EmptyState`, `ErrorState`).

In modern AI-assisted engineering, these archetypes are not treated as boilerplate to be re-authored from scratch; they are formalized as **"Foo" Templates** (`FooListScreen`, `FooListViewModel`, `FooItemsRepository`, `FooItem`, `FooListItemCard`). They provide an unambiguous blueprint that developers and AI coding agents instantiate deterministically for any feature domain (e.g., substituting `Foo` with `Article`, `Podcast`, `Product`, or `Exhibition`).

---

### First Principles from Context-Driven Development (Microsoft Agent Skills)
This repository’s template-driven philosophy is strongly influenced by the first principles articulated in Microsoft’s architectural research on coding agents:

> *"Code will be generated, not written... But frontier LLMs are extraordinarily sample efficient. The patterns you need are already encoded in their latent space from pretraining. All you need is the right activation context. That is what skills do..."*  
> — Govind Kamtamneni, Principal Research Engineer, Applied AI ([Microsoft DevBlogs, 2026](https://devblogs.microsoft.com/all-things-azure/context-driven-development-agent-skills-for-microsoft-foundry-and-azure/))

While this library intentionally avoids cloud-specific vendor SDKs or backend heavy runtimes, several foundational principles directly govern our mobile architecture:

1. **Activation Context Over Monolithic Prompts**:
   Frontier LLMs have already seen extensive Android, Kotlin, Coroutines, and Jetpack Compose code during pretraining. However, without domain-specific activation context, agents produce heterogeneous, inconsistent code (e.g., leaky abstractions, nested scaffolds, direct network observation in UI). The `*Template.md` assets provide the exact high-signal activation context needed to evoke idiomatic, bug-free implementations from the model's latent weights.

2. **Systems Thinking First, Then Skills**:
   Skills amplify architectural direction; they do not replace system design. The human engineer brings the macro mental model, module boundaries, and architectural invariants (eliminating "unknown-unknowns"). Once the architecture is defined, the coding agent accelerates implementation by adhering strictly to established templates.

3. **Combating "Context Rot" & Token Dilution**:
   Loading all skills or entire codebases into an agent’s context window simultaneously causes **context rot**:
   * Dilutes the model's attention across unrelated patterns and layers.
   * Consumes token budgets needlessly on inactive modules.
   * Causes pattern contamination (e.g., conflating Room persistence rules with Compose UI rendering).
   High signal-to-noise ratio is preserved by modularizing skills into isolated folders and strictly enforcing the **Token Sipping Protocol**.

4. **Progressive Disclosure & The Token Sipping Protocol**:
   Agents sip context incrementally—discovering capabilities via lightweight `SKILL.md` metadata, inspecting canonical `assets/*Template.md` templates for structural syntax, consulting Mermaid diagrams for dynamic sequence flow, and reading `references/documentation.md` only when resolving architectural invariants or edge cases.

---

### Anatomy of a "Foo" Template in Action

| Template Archetype | Location | Abstracted Role & Invariant Guardrails |
| :--- | :--- | :--- |
| **`FooListScreenTemplate.md`** | `ui-screen/assets/` | Stateless Compose UI screen with pull-to-refresh, stable `LazyColumn` keys, hoisted callbacks, and zero nested `Scaffold` composables. |
| **`FooListPullToRefreshViewModelTemplate.md`** | `ui-viewmodel/assets/` | Hilt ViewModel combining cold domain repository flows with `NetworkObserver` and pull-to-refresh via `stateIn(SharingStarted.WhileSubscribed(5_000))`. |
| **`OfflineFirstFooItemsRepositoryTemplate.md`** | `data-repository/assets/` | Two-tier caching ladder (L1 `MutableStateFlow` <100ms cold start, L2 Room DB) with atomic `@Transaction` optimistic outbox writes. |
| **`FooItemTemplate.md`** | `data-model/assets/` | Clean domain entity completely isolated from Android SDK imports, Room annotations, and network wire serialization. |
| **`FooListItemCardTemplate.md`** | `ui-screen/assets/` | Modular Tier-4 card composable encapsulating media previews, title/body layout, and interactive engagement slots. |
| **`OutboxActionDaoTemplate.md`** | `core-database-outbox-dao/assets/` | Durable FIFO SQLite queue ensuring guaranteed delivery of user mutations without UI blocking. |

---

### Citations & References
* Govind Kamtamneni, *Context-Driven Development: Agent Skills for Microsoft Foundry and Azure* (Microsoft All Things Azure DevBlog, January 21, 2026). [Article Link](https://devblogs.microsoft.com/all-things-azure/context-driven-development-agent-skills-for-microsoft-foundry-and-azure/) | [GitHub Skills](https://github.com/microsoft/skills)
* Return Zero, *Android App Template: Architecture, Offline-First Sync & Multi-Module Design* (2026). [Return Zero Architecture](https://returnzero.dev/study/mobile/design/android-app-template)
* agentskills.io, *Agent Skills Specification for AI Coding Assistants* (2026). [agentskills.io](https://agentskills.io/home)

