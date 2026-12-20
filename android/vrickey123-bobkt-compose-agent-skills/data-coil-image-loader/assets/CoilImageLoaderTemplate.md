```kotlin
package com.example.fooapp.core.image

import android.content.Context
import coil.ImageLoader
import coil.disk.DiskCache
import coil.memory.MemoryCache
import okhttp3.OkHttpClient

fun newImageLoader(context: Context, appOkHttpClient: OkHttpClient): ImageLoader {
    val imageLoader = ImageLoader.Builder(context)
        .memoryCache { MemoryCache.Builder(context).maxSizePercent(0.125).build() }  // Allocates 1/8th of app heap budget
        .diskCache { DiskCache.Builder().maxSizeBytes(200L * 1024 * 1024).build() }  // 200 MB disk allocation
        .okHttpClient(appOkHttpClient)  // Reuses shared OkHttpClient connection pool and TLS session cache
        .build()
    return imageLoader
}
```