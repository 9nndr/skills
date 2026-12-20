```kotlin
package com.example.fooapp.core.ui.image

import android.content.Context
import coil.request.ImageRequest
import coil.size.Scale
import coil.size.Size

fun buildOptimizedImageRequest(context: Context, url: String): ImageRequest {
    return ImageRequest.Builder(context)
        .data(url)
        .size(Size(400, 225))                       // Downsamples bitmap to target dimensions to minimize heap usage
        .scale(Scale.FILL)                          // Scales and crops content to match container bounds
        .allowHardware(true)                        // Enables hardware bitmaps for zero-copy GPU rendering
        .build()
}
```