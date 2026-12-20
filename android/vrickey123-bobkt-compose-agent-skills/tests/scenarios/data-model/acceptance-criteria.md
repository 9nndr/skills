# Data Model Acceptance Criteria

**Domain**: `data-model`
**Purpose**: Skill testing acceptance criteria for pure domain models, immutability, and layer separation.

---

## 1. Correct Import Patterns

### 1.1 Serialization & Compose Immutability Imports
#### ✅ CORRECT: Immutability Markers
```kotlin
package com.example.fooapp.feature.foo_detail.api.model

import androidx.compose.runtime.Immutable
import kotlinx.serialization.Serializable
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Leaking Database or Network Annotations into Domain Model
```kotlin
// WRONG - Domain models in -api must NOT import Room or Ktor annotations
import androidx.room.Entity
import androidx.room.PrimaryKey
import io.ktor.client.statement.HttpResponse
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Immutable Data Class
```kotlin
@Immutable
data class FooDetail(
    val id: String,
    val title: String,
    val insets: List<DetailInsetItem> = emptyList(),
)
```

### 2.2 ❌ INCORRECT: Mutable var Properties
```kotlin
// WRONG - Domain models must never expose mutable var fields
data class BadModel(
    var id: String,
    var count: Int,
)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Polymorphic Sealed Inset Hierarchy
```kotlin
sealed interface DetailInsetItem {
    val id: String
    data class Paragraph(override val id: String, val text: String) : DetailInsetItem
    data class Image(override val id: String, val url: String) : DetailInsetItem
}
```

### 3.2 ❌ INCORRECT: Any or Untyped Objects
```kotlin
// WRONG - Using Any for polymorphic item content
data class Inset(val item: Any)
```
