# Data Coil Image Loader Acceptance Criteria

**Domain**: `data-coil-image-loader`
**Purpose**: Skill testing acceptance criteria for Coil 3 ImageLoader setup and memory/disk caching policies.

---

## 1. Correct Import Patterns

### 1.1 Coil 3 Imports
#### ✅ CORRECT: ImageLoader & Cache Declarations
```kotlin
import coil3.ImageLoader
import coil3.memory.MemoryCache
import coil3.disk.DiskCache
import android.content.Context
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Image Libraries
```kotlin
// WRONG - Using Glide or Picasso in pure Coil 3 architecture
import com.bumptech.glide.Glide
import com.squareup.picasso.Picasso
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Configured ImageLoader Builder
```kotlin
fun provideImageLoader(context: Context): ImageLoader {
    return ImageLoader.Builder(context)
        .memoryCache {
            MemoryCache.Builder()
                .maxSizePercent(context, 0.25)
                .build()
        }
        .diskCache {
            DiskCache.Builder()
                .directory(context.cacheDir.resolve("image_cache"))
                .maxSizeBytes(100L * 1024 * 1024)
                .build()
        }
        .build()
}
```

### 2.2 ❌ INCORRECT: Unbounded Caches
```kotlin
// WRONG - Missing cache limits causes OutOfMemoryError
MemoryCache.Builder().build()
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Crossfade Animation
```kotlin
crossfade(true)
```

### 3.2 ❌ INCORRECT: Direct Bitmap Recycling in Coil
```kotlin
// WRONG - Manual bitmap recycling breaks Coil memory cache
bitmap.recycle()
```
