# RemoteDataSource (Network)

The `RemoteDataSource` is built on OkHttp + Retrofit and serves as the network gateway for the application. It encapsulates network serialization, authorization interceptors, connection pooling, and HTTP wire contracts.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Network Layer (`:core:network`) |
| **Primary API** | `RemoteDataSource`, `RetrofitAppApi`, `NetworkObserver` |
| **Key Collaborators** | `OkHttpClient`, `Retrofit`, `OfflineFirstFooItemsRepository` |

---

## Public API

| Function / Method | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `getItems()` | `cursor: String? = null, limit: Int = 20` | `NetworkItemsPage` | `suspend` (`Dispatchers.IO`) | Fetches paginated items envelope from REST API. |
| `getItemDetail()` | `itemId: String` | `NetworkItem` | `suspend` (`Dispatchers.IO`) | Fetches single authoritative item wire model by ID (Pattern 1). |
| `getDetail()` | `itemId: String` | `NetworkDetail` | `suspend` (`Dispatchers.IO`) | Fetches authoritative full-content detail payload with polymorphic insets (Pattern 2). |
| `performAction()` | `itemId: String, actionId: String, action: NetworkOutboxActionRequest` | `NetworkOutboxActionResponse` | `suspend` (`Dispatchers.IO`) | Dispatches idempotent POST mutation with UUID dedup key. |

---

## Data Models & Schema

### `NetworkItemsPage` (Pagination Envelope)
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `items` | `List<NetworkItem>` | Yes | List of feed items for the requested page window. |
| `nextCursor` | `String?` | No | Opaque server-minted cursor token for requesting the next page window (`APPEND`). `null` when end of feed is reached. |

### `NetworkItem` (Item Wire Model)
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `String` | Yes | Unique server-side identifier for the item (UUID or slug). |
| `authorId` | `String` | Yes | User ID of the content creator. |
| `createdAt` | `Instant` | Yes | ISO-8601 creation timestamp. |
| `title` | `String` | Yes | Body content / title of the post. |
| `likeCount` | `Long` | Yes | Total aggregate likes counter. |
| `commentCount` | `Long` | Yes | Total aggregate comments counter. |
| `liked` | `Boolean` | Yes | Whether the authenticated user has liked this item. |
| `imageUrl` | `String?` | No | Optional URL to remote hero image asset. |
| `imageAspectRatio` | `Float?` | No | Pre-computed image width/height aspect ratio to prevent Cumulative Layout Shift (CLS). |

### `NetworkOutboxActionRequest` (Mutation Request)
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `actionId` | `String` | Yes | Client-minted UUID idempotency key preventing duplicate server executions. |
| `kind` | `String` | Yes | Mutation kind (`LIKE`, `UNLIKE`, `COMMENT`). |
| `payload` | `String?` | No | Optional serialized metadata or user comment text. |

### `NetworkOutboxActionResponse` (Mutation Response)
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `item` | `NetworkItem` | Yes | Authoritative updated item state from the server after mutation is reconciled. |

### `NetworkDetail` (Full Detail Content Envelope - Pattern 2)
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `String` | Yes | Authoritative entity identifier. |
| `title` | `String` | Yes | Headline or full title string. |
| `authorId` | `String` | Yes | User ID of content creator. |
| `createdAt` | `String` | Yes | ISO-8601 creation timestamp string. |
| `content` | `List<NetworkDetailInset>` | Yes | Polymorphic array of rich editorial blocks. |
| `likeCount` | `Long` | Yes | Server aggregate likes count. |
| `commentCount` | `Long` | Yes | Server aggregate comments count. |
| `liked` | `Boolean` | Yes | Viewer's optimistic/server like state. |

### `NetworkDetailInset` (Polymorphic Wire Blocks - Pattern 2)
| Discriminator (`type`) | Payload Fields | Description |
| :--- | :--- | :--- |
| `"paragraph"` | `text: String` | Markdown/plain paragraph copy. |
| `"image"` | `url: String`, `aspectRatio: Float`, `caption: String?` | CDN image with pre-computed aspect ratio. |
| `"video"` | `videoUrl: String`, `durationMs: Long`, `thumbnailAspectRatio: Float` | Video stream URL with duration and thumbnail ratio. |
| `"header"` | `level: Int`, `title: String` | Section header level (1–6) and headline text. |
| `"quote"` | `quote: String`, `attribution: String?` | Blockquote with optional author citation. |

---

## Code Example

```kotlin
import kotlinx.serialization.InternalSerializationApi

@OptIn(InternalSerializationApi::class)
interface RemoteDataSource {
    suspend fun getItems(cursor: String? = null, limit: Int = 20): NetworkItemsPage
    suspend fun getItemDetail(itemId: String): NetworkItem
    suspend fun performAction(
        itemId: String,
        actionId: String,
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}
```

---

## Architectural Rules & Guardrails

### 1. Three-Tiered Error Ownership
Errors are expected states, partitioned cleanly across layers:
- **OkHttp / Network Layer**: Handles transient failures (5xx server errors, `SocketTimeoutException`) using interceptors with exponential backoff.
- **Repository Layer**: Catches non-transient 4xx HTTP failures via `safeNetworkCall` (or `safeRemoteCall`), mapping them into typed `DataError.Network` sealed values inside `Result`.
- **UI Layer**: Renders domain errors non-blockingly via banners or retry containers.

### 2. Leaking Wire Models is Prohibited
`NetworkItem` and `NetworkItemsPage` must never cross into `:domain` or `:feature:*:ui`. The repository layer must immediately map wire models to local entities or clean domain entities using `FooItemMapper`.

### 3. Shared Singleton OkHttpClient
All network traffic (API queries, outbox drains, and Coil image downloads) must share a single `@Singleton OkHttpClient` to reuse connection pools, TLS sessions, and HTTP/2 multiplexing.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Retrying 4xx HTTP Errors** | 4xx errors (e.g. 400 Bad Request, 404 Not Found) indicate permanent client errors; retrying wastes bandwidth and radio power. | Fail fast on 4xx; map directly to `DataError.Network`. |
| **Exposing Retrofit Annotations to Domain** | Couples domain use cases to Retrofit and network serialization formats. | Hide Retrofit behind pure Kotlin `RemoteDataSource` interface. |
| **Spawning Multiple OkHttpClients** | Allocates duplicate thread pools and disables HTTP/2 connection pooling. | Inject singleton `OkHttpClient` across network and image loaders. |

---

## Implementation Patterns & Templates
- [AuthTokenInterceptorTemplate.md](../assets/AuthTokenInterceptorTemplate.md)
- [AuthTokenManagerTemplate.md](../assets/AuthTokenManagerTemplate.md)
- [TokenAuthenticatorTemplate.md](../assets/TokenAuthenticatorTemplate.md)
- [RemoteDataSourceTemplate.md](../assets/RemoteDataSourceTemplate.md)
- [NetworkDetailTemplate.md](../assets/NetworkDetailTemplate.md)
- [RetryInterceptorTemplate.md](../assets/RetryInterceptorTemplate.md)
- [SafeNetworkCallTemplate.md](../assets/SafeNetworkCallTemplate.md)
- [NetworkObserverTemplate.md](../assets/NetworkObserverTemplate.md)
- [NetworkHiltModuleTemplate.md](../../arch-hilt-dependency-injection/assets/NetworkHiltModuleTemplate.md)

---

## References
- [documentation.md](../../arch-error-handling/references/documentation.md)
- [documentation.md](../../api-rest/references/documentation.md)
- [documentation.md](../../data-repository/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd4
- https://square.github.io/okhttp/
- https://square.github.io/retrofit/

---

## Dependencies
- `com.squareup.okhttp3:okhttp`
- `com.squareup.okhttp3:logging-interceptor`
- `com.squareup.retrofit2:retrofit`
- `com.squareup.retrofit2:converter-kotlinx-serialization`
- `org.jetbrains.kotlinx:kotlinx-serialization-json`
