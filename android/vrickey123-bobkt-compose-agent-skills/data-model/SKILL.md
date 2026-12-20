---
name: data-model
description: Immutable domain models, value objects, and rich content insets enforcing the Three-Model Layout in pure Kotlin (-api).
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Domain Model
  - Value Objects
  - Three-Model Layout
  - Immutability
  - Clean Architecture
---

# Domain: Entities & Value Objects

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `FooItem` | Primary immutable domain entity (`:feature:foo-list-api`) with counters and optimistic actions. |
| `FooCounters` | Server-authoritative aggregate metrics (`likeCount`, `commentCount`). |
| `FooActions` | Client-authoritative optimistic action state flags (`liked: Boolean`). |
| `FooDetail` | Full-content domain model (Pattern 2) hosting polymorphic rich insets. |
| `DetailInsetItem` | Polymorphic sealed content hierarchy (`Paragraph`, `Image`, `Video`, `Header`, `Quote`). |

## Core Rules & Guardrails
1. **Pure Kotlin Purity**: Zero Room (`@Entity`) or serialization (`@Serializable`) annotations in domain entities.
2. **Three-Model Layout**: Maintain strict separation between Domain (`FooItem`), SQLite (`ItemEntity`), and Wire (`NetworkItem`).
3. **Immutability Invariant**: All entity properties must be declared as `val`; updates use `.copy()`.
4. **Pattern 1 Default**: Default to `FooItem` / `FooItemDetail`; use `FooDetail` only when dedicated detail model is explicitly requested.

## Code Templates & Assets
- [FooItemTemplate.md](assets/FooItemTemplate.md): Feed domain entity with counters and optimistic actions.
- [FooItemDetailTemplate.md](assets/FooItemDetailTemplate.md): Pattern 1 composite detail model with comments.
- [FooDetailTemplate.md](assets/FooDetailTemplate.md): Pattern 2 full-content dedicated detail model.
- [DetailInsetItemTemplate.md](assets/DetailInsetItemTemplate.md): Pattern 2 polymorphic sealed content insets.
- [FooCountersTemplate.md](assets/FooCountersTemplate.md): Server-authoritative aggregate counters value object.
- [FooActionsTemplate.md](assets/FooActionsTemplate.md): Client-authoritative optimistic action flags.
- [FooActionKindTemplate.md](assets/FooActionKindTemplate.md): Action type discriminator enum.
- [OutboxActionTemplate.md](assets/OutboxActionTemplate.md): Domain representation of pending outbox operations.
- [ActionStateTemplate.md](assets/ActionStateTemplate.md): Outbox execution lifecycle status enum.

## References
- [Data Model Reference Documentation](references/documentation.md)
- [Return Zero Domain Model Specifications](https://returnzero.dev/study/mobile/design/android-app-template#model-and-api)

## Trigger Phrases
- "FooItem", "FooDetail", "Three-Model Layout"
- "domain entity", "FooCounters", "FooActions"
- "DetailInsetItem", "pure Kotlin domain"
