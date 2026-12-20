# Data Models (Domain)

Domain models represent the pure Kotlin business entities (`FooItem`, `FooItemDetail`, `FooCounters`, `FooActions`, `OutboxAction`, `Comment`) consumed by ViewModels and Compose screens. They enforce the Three-Model Layout, decoupling UI state and domain rules from SQLite Room schemas and HTTP wire contracts.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Domain Layer (`:feature:foo-list-api`, `:feature:foo-detail-api`) |
| **Primary API** | `FooItem`, `FooItemDetail`, `FooDetail`, `DetailInsetItem`, `FooCounters`, `FooActions` |
| **Key Collaborators** | `FooItemsRepository`, `FooDetailRepository`, UseCases |

---

## Data Models & Schema

### `FooItem` (`Domain Model`)
*The primary entity model rendered across `FooListScreen` and `FooDetailScreen`.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `String` | Required | — | Server-assigned unique entity identifier; stable across edits. |
| `authorId` | `String` | Required | — | User identifier of the entity author. |
| `createdAt` | `Instant` | Required | — | UTC creation timestamp. |
| `title` | `String` | Required | — | Primary display title or description. |
| `counters` | `FooCounters` | Required | `FooCounters()` | Aggregate counts (likes, comments); server-side eventually consistent. |
| `actions` | `FooActions` | Required | `FooActions()` | Viewer state (`liked: Boolean`); locally optimistic (<16ms). |
| `imageUrl` | `String?` | Nullable | `null` | Optional CDN URL for visual image asset. |
| `imageAspectRatio` | `Float?` | Nullable | `null` | Pre-calculated aspect ratio for layout-shift-free rendering. |

### `FooCounters` (`Value Object`)
*Represents server-side, eventually consistent counts.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `likes` | `Long` | Required | `0L` | Total number of likes acknowledged by server. |
| `comments` | `Long` | Required | `0L` | Total number of comments published. |

### `FooActions` (`Value Object`)
*Represents user-specific, locally optimistic action state.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `liked` | `Boolean` | Required | `false` | Immediate viewer like status, flipped optimistically before server ACK. |

### `OutboxAction` (`Domain & Queue Entity`)
*Represents a queued local mutation destined for idempotent backend synchronization.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `String` | Required | `UUID.randomUUID().toString()` | Client-generated deduplication idempotency key. |
| `itemId` | `String` | Required | — | Target entity identifier undergoing mutation. |
| `kind` | `FooActionKind` | Required | — | Action kind discriminator (`LIKE`, `UNLIKE`, `COMMENT`). |
| `payload` | `String?` | Nullable | `null` | Action payload body (e.g. comment string). |
| `state` | `ActionState` | Required | `ActionState.PENDING` | Queue lifecycle status (`PENDING`, `SENT`, `FAILED`). |
| `createdAt` | `Instant` | Required | `Clock.System.now()` | Local queue insertion timestamp for FIFO ordering. |

### `FooItemDetail` (`Presentation Model`)
*Composite model combining item details with observed comments (Pattern 1).*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `item` | `FooItem` | Required | — | Base domain entity. |
| `comments` | `List<Comment>` | Required | `emptyList()` | List of comments observed from the repository. |

### `FooDetail` (`Dedicated Domain Model`)
*Full content payload domain entity for detail views (Pattern 2 - vrickey123 specification).*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `String` | Required | — | Authoritative entity ID matching server entity. |
| `title` | `String` | Required | — | Headline / display title of the detail view. |
| `authorId` | `String` | Required | — | Author identifier. |
| `createdAt` | `Instant` | Required | — | Creation timestamp. |
| `content` | `List<DetailInsetItem>` | Required | — | Ordered list of polymorphic rich content insets. |
| `counters` | `FooCounters` | Required | `FooCounters()` | Server-authoritative counts (`likes`, `comments`). |
| `actions` | `FooActions` | Required | `FooActions()` | Locally optimistic viewer action state (`liked`). |

### `DetailInsetItem` (`Polymorphic Value Object Hierarchy`)
*Heterogeneous content blocks composing rich article / detail views (Pattern 2).*

| Sealed Inset Variant | Parameters / Fields | Role / UI Rendering |
| :--- | :--- | :--- |
| `ParagraphInset` | `text: String` | Formatted body text / markdown copy. |
| `ImageInset` | `url: String`, `aspectRatio: Float`, `caption: String? = null` | Aspect-ratio-constrained CDN image with optional caption. |
| `VideoInset` | `videoUrl: String`, `durationMs: Long`, `thumbnailAspectRatio: Float` | Embedded media player or video thumbnail preview. |
| `HeaderInset` | `level: Int`, `title: String` | Section header or sub-headline (`H1`, `H2`, `H3`). |
| `QuoteInset` | `quote: String`, `attribution: String? = null` | Callout blockquote with optional speaker/source attribution. |

---

## The Three-Model Layout

Reusing a single data class across the network, database, and UI breaks offline-first architectures. Every data entity must exist in three strictly decoupled forms:

| Layer | Naming Pattern | Example | Role |
| :--- | :--- | :--- | :--- |
| **Network (Wire)** | `Network*` | `NetworkItem`, `NetworkItemsPage` | Wire contracts as the server ships them over HTTP / JSON. |
| **Database (L2 Cache)** | `*Entity` | `ItemEntity`, `ItemRemoteKeyEntity` | SQLite schema that survives migrations and provides reactive Room queries. |
| **Domain (Business)** | `*` (Plain) | `FooItem`, `FooCounters`, `FooActions` | Pure Kotlin business models consumed by ViewModels and Compose screens. |

---

## Architectural Rules & Guardrails

### 1. Domain Layer Purity
Domain models must contain **zero Android platform imports** (`android.*`, `androidx.*`). Pure Kotlin data classes allow instantaneous JVM testing without Android dependencies or SQLite mocking.

### 2. Client-Generated Idempotency Keys
The `OutboxAction.id` must be generated on the client via a UUID before SQLite transaction commit. This key is forwarded as an HTTP `Idempotency-Key` header, guaranteeing that network retries never duplicate mutations on the backend.

### 3. Server Authoritative Counters vs Viewer Optimistic Actions
Never conflate `FooCounters` (eventually consistent numbers aggregated on the server) with `FooActions` (locally optimistic boolean flags). Decoupling them allows instant `<16ms` UI toggle confirmation while tolerating eventual server convergence.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Reusing Network Models in UI** | Wire schema changes ripple through the entire app and break offline caching. | Strictly map `NetworkItem` -> `ItemEntity` -> `FooItem`. |
| **Android Framework Types in Domain** | `android.net.Uri` or `Bundle` inside data classes breaks pure JVM tests. | Use plain `String` for URIs and pure Kotlin value objects. |
| **Mutable Data Models** | Mutable `var` properties allow state corruption across coroutines and recomposition branches. | Declare all domain fields as immutable `val`. |
| **Missing Idempotency Key on Outbox** | Network retries can duplicate likes, comments, or purchases on the backend. | Generate client-side UUID `id` and pass as `Idempotency-Key`. |

---

## Implementation Patterns & Templates
- [FooItemTemplate.md](../assets/FooItemTemplate.md)
- [FooItemDetailTemplate.md](../assets/FooItemDetailTemplate.md)
- [FooDetailTemplate.md](../assets/FooDetailTemplate.md)
- [DetailInsetItemTemplate.md](../assets/DetailInsetItemTemplate.md)
- [FooCountersTemplate.md](../assets/FooCountersTemplate.md)
- [FooActionsTemplate.md](../assets/FooActionsTemplate.md)
- [FooActionKindTemplate.md](../assets/FooActionKindTemplate.md)
- [ActionStateTemplate.md](../assets/ActionStateTemplate.md)
- [OutboxActionTemplate.md](../assets/OutboxActionTemplate.md)
- [CommentTemplate.md](../assets/CommentTemplate.md)

---

## References
- [data-repository/references/documentation.md](../../data-repository/references/documentation.md)
- [domain-usecase/references/documentation.md](../../domain-usecase/references/documentation.md)
- [arch-mobile-system-design/references/documentation.md](../../arch-mobile-system-design/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#model-and-api
- https://returnzero.dev/study/mobile/concepts/offline-first-and-sync#the-three-model-layout

---

## Dependencies
- `org.jetbrains.kotlinx:kotlinx-datetime`
- `org.jetbrains.kotlinx:kotlinx-serialization-json`