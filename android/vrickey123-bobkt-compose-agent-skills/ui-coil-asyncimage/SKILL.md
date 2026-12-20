---
name: ui-coil-asyncimage
description: Render remote images in Jetpack Compose using Coil AsyncImage with zero Cumulative Layout Shift (CLS) via Modifier.aspectRatio.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - AsyncImage
  - Coil
  - CLS Elimination
  - Aspect Ratio
  - Downsampling
---

# Presentation: Coil AsyncImage & Layout Stability

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `AsyncImage` | Coil Compose image loader executing asynchronous fetch, decode, and render pipelines. |
| Zero CLS Reservation | Pre-allocating layout bounds via `Modifier.aspectRatio` before pixels arrive over network. |
| `ImageRequest` | Configuration builder specifying crossfade animations, target dimensions, and context. |
| `ContentScale.Crop` | Uniform image scaling preventing letterboxing and maintaining consistent grid bounds. |

## Core Rules & Guardrails
1. **Reserve Space Early**: Always specify `Modifier.aspectRatio` or explicit dimensions to prevent layout jumps.
2. **ContentScale.Crop**: Avoid letterboxing and uneven margins across heterogeneous image dimensions.
3. **Downsample on Decode**: Never decode unconstrained multi-megapixel bitmaps into JVM heap memory.
4. **Accessibility Compliance**: Pass meaningful `contentDescription` for content; pass `null` for decorative images.

## Code Example
```kotlin
AsyncImage(
    model = ImageRequest.Builder(LocalContext.current)
        .data(imageUrl)
        .crossfade(true)
        .build(),
    contentDescription = contentDescription,
    contentScale = ContentScale.Crop,
    modifier = modifier.fillMaxWidth().aspectRatio(aspectRatio).clip(RoundedCornerShape(8.dp))
)
```

## References
- [Coil AsyncImage Documentation](references/documentation.md)
- [Return Zero Deep Dive 07: Image Loading](https://returnzero.dev/study/mobile/design/android-app-template#dd7)

## Trigger Phrases
- "AsyncImage", "Coil Compose", "Modifier.aspectRatio"
- "zero CLS image", "ImageRequest crossfade", "remote image loading"
