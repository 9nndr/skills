# Parallel Agent Execution (optional)

Speed up `checklists/new-feature.md` by fanning independent layers out to concurrent subagents. **Only when the harness supports spawning subagents**:

- **Claude Code** — Task/Agent tool; plugin installs ship ready lane agents (`agents/kmp-*.md`).
- **Cursor 2.4+** — native subagents (parallel child agents with their own context). Spawn one generic subagent per lane and paste the matching `agents/kmp-*.md` body + the prompt recipe below as its task prompt.
- **Antigravity** — the main agent can spawn subagents programmatically; same lane-prompt approach as Cursor.
- **No subagents** (Copilot CLI, plain Codex, older versions of the above): execute the same phases sequentially in the order below; everything else in this file still applies as an ordering contract.

Capability check beats tool-name check: if you can spawn parallel child agents with isolated context, fan out; if not, go sequential. Never guess — a hallucinated fan-out that runs in one context produces interleaved half-files.

## Why this is safe

Clean Architecture makes the fan-out legal: once `domain/` (models, repository interfaces, use cases) and the `.sq` schema exist, the data / features / presentation layers depend only on those contracts — never on each other. Each parallel agent owns a disjoint set of files.

## Phase plan

```
Phase A — SERIAL (orchestrator itself, never delegated):
  1. spec.md            (.claude/docs/<feat>/spec.md — developer approves)
  2. domain/            (models + <Feature>Error + repository interface + use cases)
  3. sqldelight/<pkg>/<entity>.sq   (offline-first/hybrid only)
  4. Gradle build once  → SqlDelight codegen exists before Phase B compiles against it

Phase B — PARALLEL (one agent per lane, disjoint file sets):
  Agent "data"          → data/local/dao/, data/remote/dto/, data/remote/datasource/<feat>/,
                          data/repository/<Entity>RepositoryImpl.kt,
                          utils/errorMappers/<Feature>ErrorMapper.kt
  Agent "features"      → features/<feat>/ (State, Event, UseCases bundle, ViewModel)
  Agent "presentation"  → composeApp Screen, iOS SwiftUI wrapper, navigation route registration
  Agent "tests"         → unit tests for use cases (mock repository) + ErrorMapper tests

Phase C — SERIAL (orchestrator, after ALL Phase B agents return):
  1. Koin wiring        (single merge point — see "Shared files" below)
  2. Build Android + iOS
  3. Fix cross-lane mismatches (orchestrator, not re-spawned agents)
  4. Run Phase 6 verification from checklists/new-feature.md
```

## Shared files — the hard rule

Two agents must NEVER write the same file. Files with multiple touchpoints are **orchestrator-only, Phase C**:

| File | Why |
|---|---|
| Koin `AppModule` / `commonModule` | Every lane produces registrations — orchestrator merges them |
| Navigation graph / `Screen` sealed class | Presentation lane may PROPOSE the route; orchestrator applies it if other features' routes live in the same file |
| `libs.versions.toml`, `build.gradle.kts` | Version Resilience Protocol — orchestrator only |
| `spec.md` | Written in Phase A, read-only afterwards |

Each Phase B prompt must state: "Do NOT touch DI modules, navigation graphs, or Gradle files. Output needed registrations as a comment block at the end of your report."

## What each Phase B agent must receive in its prompt

Subagents share no conversation context. Pass explicitly:

1. The approved `spec.md` content (or path).
2. The **full text of the domain contracts** it codes against (repository interface, models, error type) — not just paths.
3. The STEP 0 answers (data strategy, DB, ViewModel base, backend, UI stack).
4. Paths of the exact skill templates for its lane (e.g. data lane: `templates/repository/offline-first.kt.md`, `templates/remote-datasource.kt.md`, `templates/error-handling.kt.md`).
5. The package name and existing code conventions (point at one existing feature as reference if the project has one).
6. The shared-files prohibition above.

## Failure handling

- An agent returns broken/nonconforming code → orchestrator fixes it in Phase C or re-runs that one lane; never re-runs the whole fan-out.
- Compile errors in Phase C are usually cross-lane naming drift (DTO field vs `.sq` column, event name vs screen callback). Orchestrator resolves against `spec.md` as the source of truth.
- If two lanes both needed a helper that doesn't exist (e.g. a formatter in `utils/`), orchestrator creates it once in Phase C and rewires.

## When NOT to parallelize

- Feature touches ≤ ~4 files (small remote-only feature) — spawn overhead exceeds the win; go sequential.
- Modify-feature flow (`checklists/modify-feature.md`) — diffs are cross-layer and entangled; sequential.
- New-project scaffold — mostly serial by nature (Gradle → codegen → everything); only the per-feature slices inside it parallelize.

## Claude Code plugin agents

When installed as a Claude Code plugin, this skill ships lane agents (`agents/kmp-data-layer.md`, `agents/kmp-feature-layer.md`, `agents/kmp-presentation-layer.md`, `agents/kmp-test-writer.md`). Prefer spawning those (they carry the lane rules already); fall back to general-purpose subagents with the prompt recipe above otherwise. The user sees each agent as a live task row in the Claude Code UI while they run concurrently.
