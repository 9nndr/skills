---
name: arch-mobile-system-design
description: Top-level architectural authority for Return Zero 6-layer offline-first mobile system design (UI, Domain, Data, Local Storage, Network, Backend).
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - System Design
  - 6-Layer Architecture
  - Offline-First
  - Return Zero
  - Clean Architecture
---

# Architecture: Mobile System Design

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| 6-Layer Architecture | Rigorous separation: UI, Domain, Data, Local Storage, Network Sync, Backend. |
| Two-Tier Read Ladder | L1 memory (<100ms cold start) $\rightarrow$ L2 SQLite $\rightarrow$ background network fetch. |
| Optimistic Write Seam | Instant local commit (<16ms) + durable SQLite Outbox $\rightarrow$ WorkManager background drain. |
| Three-Model Layout | Separation between Wire (`NetworkItem`), Storage (`ItemEntity`), and Domain (`FooItem`). |

## 6-Layer Architecture Flow

```mermaid
graph TD
    UI["1. UI (Screens + ViewModels)"] --> Domain["2. Domain (UseCases)"] --> Data["3. Data (Repository SSOT)"]
    Data --> Storage["4. Local Storage (L1 StateFlow + L2 Room)"]
    Data --> Network["5. Network Sync (OutboxDispatcher)"] --> Backend["6. Remote Backend (REST API)"]
```

## Core Rules & Guardrails
1. **Layer Purity**: Domain layer must have zero Android platform imports (`android.*`).
2. **Three-Model Layout**: Never leak database annotations or wire formats into the domain.
3. **Repository Convergence**: Only the repository knows both cache and network exist.
4. **Performance Budgets**: Cold start rendered in <100ms; optimistic mutation in <16ms.

## Code Templates & Sequence Diagrams
- [HappyPath1_ColdStartRead.md](assets/HappyPath1_ColdStartRead.md): L1/L2 read sequence diagram.
- [HappyPath2_OptimisticMutation.md](assets/HappyPath2_OptimisticMutation.md): Outbox optimistic mutation sequence.
- [HappyPath3_PushSync.md](assets/HappyPath3_PushSync.md): Silent push invalidation sequence.
- [flowchart_mobile_system_desgin_six_layer.md](assets/flowchart_mobile_system_desgin_six_layer.md): Full 6-layer architecture flowchart.

## References
- [System Design Documentation](references/documentation.md)
- [Return Zero Android App Template](https://returnzero.dev/study/mobile/design/android-app-template#design)

## Trigger Phrases
- "6-layer mobile architecture", "Return Zero system design", "Three-Model Layout"
- "offline-first system design", "optimistic mutation outbox", "cold start <100ms"
