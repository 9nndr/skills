# Coil ImageLoader (Data)

The Coil `ImageLoader` is the singleton image orchestration engine. It coordinates bitmap requests across an LRU in-memory cache, an on-disk cache, and the shared network stack, enforcing strict memory budgets (`12.5%` heap) and disk bounds (`200MB`).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Data & Media (`:core:image`, `:app`) |
| **Primary API** | `ImageLoader`, `MemoryCache`, `DiskCache` |
| **Key Collaborators** | `OkHttpClient`, `AsyncImage`, `Context` |

---

## Public API

| Function / Property | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `execute()` | `request: ImageRequest` | `ImageResult` | `suspend` (`Dispatchers.IO`) | Executes image request against memory cache, disk cache, or network. |
| `enqueue()` | `request: ImageRequest` | `Disposable` | Main-safe Coroutine | Asynchronously fetches image and binds result to target. |
| `memoryCache` | None | `MemoryCache?` | Read-only Property | Accessor to in-memory bitmap cache for inspection or eviction. |
| `diskCache` | None | `DiskCache?` | Read-only Property | Accessor to filesystem disk cache. |

---

## Data Models & Schema

### Cache Budget Specifications (`Performance Schema`)
*Deterministic memory and disk cache bounds matching Return Zero Deep Dive 07.*

| Cache Tier | Storage Medium | Sizing Budget | Eviction Policy | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **L1 Memory Cache** | JVM Heap (Bitmaps) | `12.5%` (`Runtime.maxMemory() / 8`) | Strong LRU | Prevents OOM while keeping visible/scrolled items instantly available. |
| **Disk Cache** | Internal `cacheDir` | `200MB` (`200L * 1024 * 1024`) | Least Recently Used | Capped to prevent unbounded storage growth on user devices. |

---

## Code Example

```kotlin
val imageLoader = ImageLoader.Builder(context)
    .memoryCache { MemoryCache.Builder(context).maxSizePercent(0.125).build() }  // Allocates 1/8th of app heap budget
    .diskCache { DiskCache.Builder().maxSizeBytes(200L * 1024 * 1024).build() }  // 200 MB disk allocation
    .okHttpClient(appOkHttpClient)  // Reuses shared OkHttpClient instance
    .respectCacheHeaders(false)    // Offline-first cache
    .build()
```

---

## Architectural Rules & Guardrails

### 1. In-Memory Cache Sizing (`12.5%` Heap Budget)
The in-memory image cache is set to `Runtime.maxMemory() / 8` (`12.5%` of JVM heap) as opposed to Coil's default of 20%. Limiting memory allocation for Coil gives more memory to Compose and background processing, which is a better use of resources towards preventing OutOfMemory errors.

### 2. Bounded Disk Cache (`200MB`)
The disk cache is pinned to `200MB` in the app's internal cache directory. This bounds storage usage while providing multi-day persistence for frequent feed assets.

### 3. Shared OkHttp Client & Connection Pool
`ImageLoader` must be configured with `okHttpClient(appOkHttpClient)` to reuse existing HTTP/2 TCP sockets, TLS handshakes, and DNS caches established with the REST API.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Multiple ImageLoader Instances** | Allocates duplicate memory caches and splits the heap budget. | Provide a single `@Singleton ImageLoader` via Hilt DI. |
| **Isolated OkHttpClient for Images** | Spawns duplicate thread pools, socket connections, and DNS resolvers. | Pass the shared application `OkHttpClient` to `ImageLoader.Builder`. |
| **Unbounded Disk Cache** | Fills user device storage, triggering OS cache purges or uninstalls. | Cap disk cache size explicitly (`200MB`). |

---

## Implementation Patterns & Templates
- [CoilImageLoaderTemplate.md](../assets/CoilImageLoaderTemplate.md)

---

## References
- [documentation.md](../../ui-coil-asyncimage/references/documentation.md)
- [documentation.md](../../core-network/references/documentation.md)

---

## Documentation Web Links
- https://coil-kt.github.io/coil/
- https://returnzero.dev/study/mobile/design/android-app-template#dd7
- https://returnzero.dev/study/mobile/concepts/image-loading-internals

---

## Dependencies
- `io.coil-kt:coil`
- `com.squareup.okhttp3:okhttp`