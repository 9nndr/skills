---
name: data-coil-image-loader
description: Configure and tune singleton Coil ImageLoader with 12.5% JVM heap cache, 200MB LRU disk cache, and onTrimMemory handling.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Coil
  - ImageLoader
  - Memory Cache
  - Disk Cache
  - onTrimMemory
---

# Data: Coil ImageLoader Singleton Configuration

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `ImageLoader` | Singleton image processor managing request queues, memory caches, and decoders. |
| 12.5% Heap Cache | Memory cache limit (`maxSizePercent(0.125)`) safeguarding against OOM crashes. |
| 200 MB Disk Cache | LRU disk cache (`maxSizeBytes(200MB)`) caching decoded assets offline. |
| Shared OkHttp Pool | Sharing app `OkHttpClient` for joint TLS session reuse and connection pooling. |

## Core Rules & Guardrails
1. **Bounded Memory Cache**: Cap memory cache to `12.5%` of available JVM heap (`maxSizePercent(0.125)`).
2. **Bounded Disk Cache**: Cap on-disk LRU disk cache to `200 MB`.
3. **Shared OkHttpClient**: ImageLoader must reuse the application `OkHttpClient` instance.
4. **Trim Memory Handling**: Evict memory caches upon receiving `TRIM_MEMORY_RUNNING_CRITICAL` signals.

## References
- [ImageLoader Documentation](references/documentation.md)
- [Return Zero Deep Dive 07: Image Memory Bounds](https://returnzero.dev/study/mobile/design/android-app-template#dd7)

## Trigger Phrases
- "ImageLoader singleton", "Coil memory cache", "Coil disk cache"
- "maxSizePercent 0.125", "onTrimMemory Coil", "shared OkHttpClient Coil"
