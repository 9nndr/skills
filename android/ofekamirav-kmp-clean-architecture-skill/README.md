<div align="center">

# 🧩 KMP Clean Architecture Skill

**An AI-assistant skill that scaffolds production-grade Kotlin Multiplatform apps — Clean Architecture, offline-first sync, cross-platform navigation, and a Firebase Functions backend — from battle-tested patterns.**

![Kotlin Multiplatform](https://img.shields.io/badge/Kotlin_Multiplatform-7F52FF?style=for-the-badge&logo=kotlin&logoColor=white)
![Jetpack Compose](https://img.shields.io/badge/Jetpack_Compose-4285F4?style=for-the-badge&logo=jetpackcompose&logoColor=white)
![SwiftUI](https://img.shields.io/badge/SwiftUI-F05138?style=for-the-badge&logo=swift&logoColor=white)

![Ktor](https://img.shields.io/badge/Ktor-087CFA?style=flat-square&logo=ktor&logoColor=white)
![Koin](https://img.shields.io/badge/Koin-DI-FF8C00?style=flat-square)
![SqlDelight](https://img.shields.io/badge/SqlDelight-DB-2C8EBB?style=flat-square)
![Firebase](https://img.shields.io/badge/Firebase-gitlive-DD2C00?style=flat-square&logo=firebase&logoColor=FFCA28)
![SKIE](https://img.shields.io/badge/SKIE-Swift_interop-F05138?style=flat-square)
![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)

</div>

---

## ✨ What it does

Install once — then any supported AI assistant knows how to:

- 🏗️ **Scaffold a new KMP project** with Clean Architecture (`domain` / `data` / `features`), after asking you 5 direction questions (data strategy, DB, iOS interop, backend depth, UI stack)
- ➕ **Add a feature end-to-end**: model → repository → use cases → ViewModel → screen → Koin wiring → navigation route
- 🔄 **Offline-first sync**: `sync_state` columns, optimistic writes with rollback, standalone sync managers, typed `SyncErrorBus`
- 🧭 **Cross-platform navigation**: sealed `Screen` + NavHost (Android) / state-driven SwiftUI switch via SKIE (iOS), or **Navigation 3** for shared Compose UI
- ☁️ **Firebase Functions backend**: `withCallable` wrapper (zod validation, rate limiting, error normalization), callable client, signed image uploads, AI/LLM proxy with local caching + RAG
- 🛡️ **Production-grade error handling**: `Result<R, E>` + `ErrorParser` + per-domain error mappers — no raw `Throwable.message` ever reaches the UI
- 🔢 **Version resilience**: zero hardcoded versions — every dependency is a `<<VERIFY_LATEST>>` token resolved to the latest **stable** release, verified per-artifact for real KMP support (`-iosArm64` on Maven Central / Google Maven) and cross-checked for pairwise compatibility (Kotlin ↔ Compose Multiplatform ↔ SKIE ↔ AGP) against the official matrices
- 📦 **Release readiness**: R8/ProGuard config generated up front (full-mode shrinking, stack-specific keep rules, consumer rules) so Play Console's app-optimization report shows green scores instead of "Low"
- ⚡ **Parallel scaffolding** (Claude Code, Cursor 2.4+, Antigravity): after the domain layer lands, data / features / presentation / tests are built by **concurrent subagents**, then merged serially (Koin wiring, builds). Claude Code plugin ships ready lane agents; Cursor/Antigravity reuse the same lane prompts with their native subagents. Assistants without subagents (Copilot CLI) run the same phases sequentially — one skill, capability-adaptive behavior

### 🆕 Modern vs Legacy — you choose

Every pattern with a newer official alternative is offered as an explicit choice:

| Concern | 🚀 Modern (recommended) | 🏛️ Legacy (still supported) |
|---|---|---|
| ViewModel | `androidx.lifecycle.ViewModel` in `commonMain` | Custom `BaseViewModel` expect/actual |
| Session storage | Single common impl on **DataStore KMP** | Per-platform DataStore / NSUserDefaults |
| Navigation (shared UI) | **Navigation 3** — backstack-as-state | Sealed `Screen` + NavHost |
| iOS interop | SKIE (JetBrains Swift Export tracked, not stable yet) | Plain framework |

---

## 🤖 Supported AI Assistants

| Assistant | Install location |
|---|---|
| ![Claude](https://img.shields.io/badge/Claude_Code-D97757?style=flat-square&logo=claude&logoColor=white) | `~/.claude/skills/` |
| ![Gemini](https://img.shields.io/badge/Antigravity-4285F4?style=flat-square&logo=googlegemini&logoColor=white) | `~/.gemini/antigravity/skills/` (global) or `<project>/.agents/skills/` |
| ![Cursor](https://img.shields.io/badge/Cursor-000000?style=flat-square) | `~/.cursor/rules/` (global) + `.cursor/rules/` (project) |
| ![Copilot](https://img.shields.io/badge/GitHub_Copilot-8957E5?style=flat-square&logo=githubcopilot&logoColor=white) | `~/.copilot/skills/` (CLI) + `.github/copilot-instructions.md` (project) |

---

## 🛠️ Setup

Pick the row that matches where you use the skill:

| Environment | How to install | Where it lands |
|---|---|---|
| **Claude Code (CLI, global)** | `./install.sh` | `~/.claude/skills/kmp-clean-architecture/` — every project on this machine |
| **Claude Code (one repo / web / cloud sessions)** | `cd <your-app-repo> && /path/to/this-repo/install.sh --project` | `<repo>/.claude/skills/kmp-clean-architecture/` — commit it; anyone who clones (and Claude Code web/cloud) gets it |
| **Claude Code via plugin marketplace** | `/plugin marketplace add ofekamirav/kmp-clean-architecture-skill` then `/plugin install kmp-clean-architecture@kmp-clean-architecture-skill` | Claude Code plugin cache, auto-updatable via `/plugin marketplace update` |
| **Codex (CLI skills)** | `./install.sh` | `~/.codex/skills/kmp-clean-architecture/` |
| **Codex (plugin)** | Repo ships `.agents/plugins/marketplace.json` + `plugins/kmp-clean-architecture/` (`.codex-plugin/plugin.json`) — add this repo as a marketplace in Codex and install from it | Codex plugin cache |
| **Cursor** | `./install.sh` | `~/.cursor/skills/kmp-clean-architecture/` (new skills standard) + `~/.cursor/rules/*.mdc` (legacy rule, kept for back-compat) |
| **Antigravity** | `./install.sh` | `~/.gemini/antigravity/skills/kmp-clean-architecture/` |
| **Copilot CLI** | `./install.sh` | `~/.copilot/skills/kmp-clean-architecture/` |
| **Claude app (chat / Cowork panel)** | Zip the `kmp-clean-architecture/` folder and upload via **Settings → Skills** | Claude app skill storage — a separate channel: it is NOT pulled from this repo or any link, so re-upload the zip to update |

```bash
chmod +x install.sh
./install.sh              # global install (all assistants on this machine)
./install.sh --project    # from an app repo: checked-in .claude/skills/ copy
```

`install.sh` first rebuilds the derived variants (generic guide, Cursor `.mdc`, Copilot instructions, Codex plugin snapshot), then copies. Running it inside this repo installs **global** targets only (guard against committing build snapshots into the skill repo).

### Updating

Every install path above creates a **static copy** — nothing updates by itself:

- **Project install** (`.claude/skills/` in your repo): `git pull` this repo, re-run `install.sh --project`, commit.
- **Plugin install** (Claude Code): `/plugin marketplace update kmp-clean-architecture-skill`.
- **Global installs** (Claude/Codex/Cursor/Antigravity/Copilot): `git pull` here, re-run `./install.sh`.
- **Claude app zip**: re-zip and re-upload via Settings → Skills.

Stale copies mostly hurt through **library versions**: templates never hardcode versions (`<<VERIFY_LATEST>>` tokens), and `kmp-clean-architecture/scripts/check-versions.sh` queries Maven Central for current stable releases — so even an old copy generates correct dependencies as long as you let the skill run its version check. Update the copy itself when templates/patterns change (see commit history).

### Uninstall

```bash
./uninstall.sh
```

### Try it

Open your assistant in any project and say:

```
start a new KMP project
```

The skill activates and asks the STEP 0 direction questions before generating a single file.

---

## 🎬 Example output

Say to your assistant (inside a project already scaffolded with this skill):

```
add a matches feature
```

After confirming the data strategy (offline-first here), the skill writes the spec first, then generates the full vertical slice:

```
.claude/docs/matches/spec.md                                  # versioned spec (Goals, GIVEN/WHEN/THEN)
shared/src/commonMain/kotlin/<pkg>/
├── domain/
│   ├── model/matches/Match.kt                                # + MatchInput, MatchError
│   ├── repository/MatchRepository.kt
│   └── usecase/matches/
│       ├── ObserveMatchesUseCase.kt
│       ├── CreateMatchUseCase.kt
│       └── DeleteMatchUseCase.kt
├── data/
│   ├── local/dao/MatchDao.kt
│   ├── remote/dto/MatchDto.kt                                # + toDomain()/toDto()
│   ├── remote/datasource/matches/MatchRemoteDataSource(.Service).kt
│   └── repository/MatchRepositoryImpl.kt                     # offline-first, optimistic writes
├── features/matches/
│   ├── MatchesState.kt · MatchesEvent.kt · MatchesUseCases.kt
│   └── MatchesViewModel.kt
└── utils/errorMappers/MatchErrorMapper.kt                    # + MatchOperation enum
shared/src/commonMain/sqldelight/<pkg>/match.sq               # sync_state + rollback queries
composeApp/.../presentation/screens/matches/MatchesScreen.kt
```

…plus the Koin registrations (`single` repo/use cases, `factory` ViewModel). The ViewModel that comes out:

```kotlin
class MatchesViewModel(
    private val useCases: MatchesUseCases,
) : ViewModel() {

    private val _uiState = MutableStateFlow<MatchesState>(MatchesState.Loading)
    val uiState: StateFlow<MatchesState> = _uiState.asStateFlow()

    private fun observe() {
        viewModelScope.launch {
            useCases.observe()
                .collect { result ->
                    _uiState.value = when (result) {
                        is Result.Success -> MatchesState.Loaded(result.data ?: emptyList())
                        is Result.Failure -> MatchesState.Error(result.error?.message ?: "Unknown")
                    }
                }
        }
    }
    // onEvent(MatchesEvent) → create/delete with optimistic local writes
}
```

This exact slice is compile-verified against current library versions (Kotlin 2.2, Ktor 3.2, Koin 4.1, SqlDelight 2.1, gitlive 2.1) on both `androidTarget` and `iosSimulatorArm64`.

## 🚫 What this skill does NOT do

| Out of scope | Use instead |
|---|---|
| Google Maps UI (map views, markers, camera) | Official Maps SDKs per platform; only Places autocomplete/details is covered |
| RevenueCat / in-app purchases & subscriptions | Vendor docs |
| Analytics/attribution SDKs (Amplitude, AppsFlyer…) | Vendor docs |
| Push-notification campaign tooling / deep-link routing beyond the shell VM hook | FCM + platform docs |
| CI/CD pipelines beyond the version-check workflow | Your CI of choice |

---

## 📂 Project Structure

```
├── kmp-clean-architecture/
│   ├── SKILL.md                 # Main skill: STEP 0 questions, core rules, red flags
│   ├── reference/               # architecture, module-structure, navigation-and-shell, tech-stack
│   ├── templates/               # UseCase, Repository (per data strategy), ViewModel (modern+legacy),
│   │   │                        # MainViewModel shell, SessionManager, Navigation (Nav3 + Android/iOS),
│   │   │                        # SqlDelight, Firestore RemoteDataSource, SyncManager,
│   │   │                        # Koin, error handling, external API client, Screen,
│   │   │                        # Google Places proxy, feature spec
│   │   └── backend/             # Firebase Functions scaffold + withCallable wrapper,
│   │                            # callable client (KMP), signed image upload, AI/LLM proxy + RAG
│   ├── agents/                  # lane agents/prompts for parallel scaffolding (Claude Code, Cursor 2.4+, Antigravity)
│   ├── checklists/              # new-project / new-feature / modify-feature checklists
│   └── scripts/                 # check-versions.sh (version drift self-check)
├── scripts/                     # Build scripts (generic / cursor / copilot variants)
├── install.sh                   # Build & install to all assistants
└── uninstall.sh                 # Remove from all assistants
```

---

## 🏛️ Architectural Blueprint

```
┌─────────────────────────────────────────────────┐
│  PRESENTATION   Compose (Android) · SwiftUI (iOS)│
│                 or shared Compose Multiplatform  │
└────────────────────────┬────────────────────────┘
                         ↓ binds ViewModels
┌─────────────────────────────────────────────────┐
│  FEATURES       ViewModel + State + Event        │
│                 + UseCases bundle · shell MainVM  │
└────────────────────────┬────────────────────────┘
                         ↓ calls
┌─────────────────────────────────────────────────┐
│  DOMAIN         models · repository interfaces   │
│                 · use cases — PURE Kotlin         │
└────────────────────────┬────────────────────────┘
                         ↑ implements
┌─────────────────────────────────────────────────┐
│  DATA           repositories · SqlDelight/Room    │
│                 · Firestore/Ktor · session · sync │
└─────────────────────────────────────────────────┘
```

1. **Presentation** — platform UI calling shared ViewModels
2. **Features** — shared ViewModels, sealed States/Events, UseCase bundles, shell `MainViewModel` (auth + sync + nav gating)
3. **Domain** — pure Kotlin: models, repository interfaces, single-method use cases
4. **Data** — repository impls, local DB (SqlDelight/Room), remote data sources (gitlive Firestore / Ktor), session, sync managers

---

## 🔄 Keeping it fresh

- `kmp-clean-architecture/scripts/check-versions.sh` — latest **stable** of every dependency from its official repo (Maven Central / Google Maven; pre-releases filtered), plus per-version proof of an iOS target (`KMP-OK` / `ANDROID-JVM` status)
- `.github/workflows/version-check.yml` — quarterly automated drift check, opens an issue on mismatch
- `.github/workflows/build-variants.yml` — rebuilds the cursor/copilot/generic variants on every push

## 📄 License

[MIT](LICENSE)
