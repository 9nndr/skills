# Arch Mobile System Design Acceptance Criteria

**Domain**: `arch-mobile-system-design`
**Purpose**: Skill testing acceptance criteria for offline caching policies, synchronization, and conflict resolution.

---

## 1. Correct Import Patterns

### 1.1 Synchronization & Caching Models
#### ✅ CORRECT: Cache Policy Contracts
```kotlin
package com.example.fooapp.core.system

import kotlin.time.Duration
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Blind Cache Invalidation
```kotlin
// WRONG - Purging entire cache on single write
cache.clear()
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Cache Policy Specification
```kotlin
enum class CacheStrategy {
    CACHE_FIRST,
    NETWORK_FIRST,
    CACHE_THEN_NETWORK,
}

data class SyncPolicy(
    val maxStaleDuration: Duration,
    val retryAttempts: Int,
    val requiresUnmeteredNetwork: Boolean,
)
```

### 2.2 ❌ INCORRECT: Hardcoded Magic Durations
```kotlin
// WRONG - Magic numbers without typed Duration
val timeout = 100000000L
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Conflict Resolution
```kotlin
enum class ConflictResolution {
    SERVER_WINS,
    CLIENT_WINS,
    TIMESTAMP_LAST_WRITE_WINS,
}
```

### 3.2 ❌ INCORRECT: Silent Conflict Overwrite
```kotlin
// WRONG - Overwriting without checking version/timestamp
localDb.save(remoteData)
```
