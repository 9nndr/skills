# AsyncImage (UI)

Coil's `AsyncImage` is the Compose-native image composable (coroutine-based, lifecycle-aware, and sharing the underlying OkHttp client with the API network stack). It renders remote and local visual assets while guaranteeing layout-shift-free rendering and automatic bitmap downsampling.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Presentation & Media (`:core:ui`, `:feature:*`) |
| **Primary API** | `AsyncImage`, `ImageRequest` |
| **Key Collaborators** | `ImageLoader`, `OkHttpClient`, `LocalContext` |

---

## Public API

| Composable | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `AsyncImage` | `model: Any?, contentDescription: String?, modifier: Modifier = Modifier, placeholder: Painter? = null, error: Painter? = null, contentScale: ContentScale = ContentScale.Fit` | `Unit` | `@Composable` (Main) | Asynchronously executes an `ImageRequest` via Coil and renders the resulting bitmap. |

---

## Data Models & Schema

### Image Presentation Attributes (`Media Schema`)
*Key wire and domain attributes driving layout-shift-free image rendering.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `imageUrl` | `String` | Required | — | Absolute HTTP/HTTPS CDN URL or local content URI. |
| `imageAspectRatio` | `Float` | Required | `1.777f` (16:9) | Pre-computed width/height aspect ratio returned by server to reserve slot before download. |
| `contentDescription` | `String?` | Nullable | `null` | Accessibility label describing visual content for screen readers. |

---

## Code Example

```kotlin
AsyncImage(
    model = item.imageUrl,
    contentDescription = item.title,
    modifier = Modifier
        .fillMaxWidth()
        .aspectRatio(item.imageAspectRatio), // Enforces fixed aspect ratio to eliminate layout shifts
    contentScale = ContentScale.Crop,
)
```

---

## Architectural Rules & Guardrails

### 1. Zero Cumulative Layout Shift (CLS) via Fixed Aspect Ratio
The `Modifier.aspectRatio(ratio)` modifier must always be applied to `AsyncImage` (or its surrounding placeholder container) before network resolution. Reserving layout dimensions before pixels download prevents sudden scroll jumping (Cumulative Layout Shift) when images decode.

### 2. Automatic Target-Size Downsampling
Coil downsamples downloaded bitmaps to the precise pixel dimensions of the rendering composable, bounded by `Size.ORIGINAL`. Never decode raw full-resolution camera assets directly into memory.

### 3. Shared OkHttp Engine
Coil must share the application's root `OkHttpClient` (configured with disk caching, certificate pinning, and connection pooling) rather than instantiating an isolated network client.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Unbounded Image Slots (Missing Aspect Ratio)** | Causes Cumulative Layout Shift (CLS) when images resolve, jarring scroll positions. | Always constrain dimensions via `Modifier.aspectRatio(ratio)` or fixed `height`. |
| **Separate OkHttpClient for Image Loading** | Multiplies connection pools, TLS handshakes, and disk cache overhead. | Inject shared `OkHttpClient` instance into Coil `ImageLoader`. |
| **Decoding Unscaled Bitmaps into Memory** | Consumes full image resolution in JVM heap, causing OutOfMemoryError (OOM) crashes. | Let Coil automatically downsample to the composable's layout target size. |

---

## References
- [documentation.md](../../data-coil-image-loader/references/documentation.md)
- [documentation.md](../../ui-screen/references/documentation.md)

---

## Documentation Web Links
- https://coil-kt.github.io/coil/
- https://returnzero.dev/study/mobile/design/android-app-template#dd7
- https://returnzero.dev/study/mobile/concepts/image-loading-internals

---

## Dependencies
- `io.coil-kt:coil-compose`
- `androidx.compose.ui:ui`
- `androidx.compose.foundation:foundation`