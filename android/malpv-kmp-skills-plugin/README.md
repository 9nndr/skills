# KMP Skills Plugin

Premium development skills for **Kotlin Multiplatform (KMP)** and **Compose Multiplatform (CMP)**.

This plugin defines consistent, production-ready standards for multi-module architecture, dependency injection, API consumption, local databases, protected storage, type-safe navigation, and UI theming.

---

## Multi-Agent Compatibility

This plugin and its skills are designed to be natively and automatically interpreted by the following artificial intelligence agents and IDE extensions:
- **Claude Code** (Native Plugin)
- **Antigravity** (Skills System)
- **Codex** (Agent Custom Instructions)
- **Opencode** (Plugin and Custom Rules Loader)

---

## Included Skills

Each skill is self-contained under the single-file (`SKILL.md`) monolithic standard, optimized for efficient context utilization by the agent:

*   **`kmp-setup-base-dependencies` (KMP Setup Base Dependencies):** Centralized dependency and plugin management (libs.versions.toml Catalog) for KMP/CMP projects.
*   **`kmp-expert-koin` (KMP Expert Koin):** Modular dependency injection standards by layers using constructor binding in Koin v4.0.0+.
*   **`kmp-expert-ktor` (KMP Expert Ktor):** Production networking standards using Ktor Client v3.0+ configured with secure token refresh (`Auth` plugin), sanitized logging free of credential leaks, serialization with `encodeDefaults = true`, native mobile caching, and unit testing with `MockEngine`.
*   **`kmp-expert-room` (KMP Expert Room):** Database persistence standards using AndroidX Room KMP with structured migrations and dependency injection.
*   **`kmp-expert-navigation` (KMP Expert Navigation):** Type-safe navigation in Compose Multiplatform using Compose Navigation 2.8.0+ and central `Actions` controllers.
*   **`kmp-expert-presentation` (KMP Expert Presentation):** ViewModel and UI-state standards — single `UiState` per screen, `viewModelScope`, session restore and navigation gating, and Compose consumption via `koinViewModel`.
*   **`kmp-encrypted-storage` (KMP Encrypted Storage):** Protected key-value persistence using `multiplatform-settings` with hardware-secured native backends (`EncryptedSharedPreferences` on Android and `Keychain` on iOS).
*   **`kmp-modular-architecture` (KMP Modular Architecture):** Gradle multi-module project structure design (:shared, :core, :features) and native Xcode framework exports.
*   **`mobile-design` (Mobile Design):** Design tokens and theming for Compose Multiplatform — creates or audits `DESIGN.md`, maps its tokens to `MaterialTheme`, and enforces touch ergonomics. The only skill here that interviews the user: it never invents a visual identity on its own.

---

## How These Skills Compose

The skills are a **composable toolkit** an agent can route by task. They deliberately separate **capability mechanics** from **physical placement**, so each skill works standalone in *any* architecture — modular or single-module — and composes with the others:

- **Base — `kmp-setup-base-dependencies`:** versions + minimal project. Apply first.
- **Architecture (optional) — `kmp-modular-architecture`:** maps logical layers to Gradle modules (feature + layers). Apply **only** if the project is (or will be) modular. It is the single place that owns physical module layout.
- **Capabilities — `kmp-expert-ktor`, `kmp-expert-room`, `kmp-encrypted-storage`, `kmp-expert-koin`, `kmp-expert-navigation`, `kmp-expert-presentation`:** each teaches one capability's mechanics in **logical layers** (infrastructure / data / domain / presentation) and platform boundaries (`commonMain` / `androidMain` / `iosMain`). They do **not** assume a specific module layout.

### Skills that share a surface

Some skills touch the same code and must be composed, not confused:

- **One screen, three owners:** `kmp-expert-navigation` owns routes and `Actions` (*where* the screen goes); `kmp-expert-presentation` owns the ViewModel and `UiState` (*what* the screen knows); `mobile-design` owns theming and components (*how* the screen looks). Apply them in that order — styling a screen before its state contract is settled is rework. `mobile-design` is also the one skill that **asks before acting**: a visual identity is a product decision, not a default an agent may pick.
- **Database + Storage are complementary, not interchangeable.** `kmp-expert-room` owns the local relational database (cacheable, non-sensitive data). `kmp-encrypted-storage` owns sensitive key-value persistence (tokens, credentials) via platform-native encryption (Keychain / EncryptedSharedPreferences). Never store credentials in Room — they go to encrypted storage.
- **A data layer with no consumer is not a feature.** `kmp-expert-ktor` and the database skills produce repositories that nothing calls until `kmp-expert-presentation` binds them to a screen. If the screens still render placeholder data, the capability is not integrated regardless of what compiles.

### Routing for an autonomous agent

1. Apply `kmp-setup-base-dependencies`.
2. Decide the architecture:
   - **Modular** (feature + layers): apply `kmp-modular-architecture`, then place each capability's code in its module (shared infrastructure → `core:*`; a feature's data/domain/presentation → `features:*`).
   - **Single-module**: skip the architecture skill; each capability's logical layers become **packages** under `commonMain` (and the platform source sets).
3. Apply capability skills as the task requires; use step 2 to decide **where** their code physically lives.

This is why the capability skills never hardcode module paths: a Repository belongs to "the data layer" — which is `features:x/data` in a modular project and a `data` package in a single-module one.

---

## Installation

### Claude Code (Plugin Method)
Install the plugin pointing to the directory path:
```bash
/plugin install kmp-skills@path/to/kmp-skills-plugin
```

### Claude Code (Manual Method)
Copy the skill directories directly into your local Claude Code skills folder:
```bash
cp -r kmp-skills-plugin/plugins/kmp-skills/skills/* ~/.claude/skills/
```

### Antigravity
Copy the skill directories directly into your global agent skills configuration folder:
```bash
cp -r kmp-skills-plugin/plugins/kmp-skills/skills/* ~/.gemini/config/skills/
```

### Codex & Opencode
Copy the skill directories into your workspace agent folder for project-level custom rules:
```bash
mkdir -p .agent/skills/
cp -r kmp-skills-plugin/plugins/kmp-skills/skills/* .agent/skills/
```

---

## License

This plugin is licensed under the [MIT](LICENSE) License.
