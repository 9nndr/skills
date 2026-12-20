# UI Coil AsyncImage Acceptance Criteria

**Domain**: `ui-coil-asyncimage`
**Purpose**: Skill testing acceptance criteria for Coil 3 Compose AsyncImage and accessibility declarations.

---

## 1. Correct Import Patterns

### 1.1 Coil 3 Compose Imports
#### ✅ CORRECT: AsyncImage Composable
```kotlin
import coil3.compose.AsyncImage
import coil3.compose.SubcomposeAsyncImage
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Coil 2 Imports
```kotlin
// WRONG - Using Coil 2 package in Coil 3 codebase
import coil.compose.AsyncImage
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: AsyncImage with Accessibility & Modifier
```kotlin
@Composable
fun FooItemThumbnail(
    imageUrl: String,
    contentDescription: String?,
    modifier: Modifier = Modifier,
) {
    AsyncImage(
        model = imageUrl,
        contentDescription = contentDescription,
        modifier = modifier,
        contentScale = ContentScale.Crop,
    )
}
```

### 2.2 ❌ INCORRECT: Missing contentDescription
```kotlin
// WRONG - contentDescription is mandatory for accessibility
AsyncImage(model = url)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Slot Handling with SubcomposeAsyncImage
```kotlin
SubcomposeAsyncImage(
    model = imageUrl,
    contentDescription = contentDescription,
    loading = { CircularProgressIndicator() },
    error = { Icon(Icons.Default.Warning, contentDescription = null) },
)
```

### 3.2 ❌ INCORRECT: Blocking Image Downloads in Composable
```kotlin
// WRONG - Downloading image stream synchronously on UI thread
URL(imageUrl).openStream()
```
