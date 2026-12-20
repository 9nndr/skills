# Core Outbox Dispatcher Acceptance Criteria

**Domain**: `core-outbox-dispatcher`
**Purpose**: Skill testing acceptance criteria for background sync workers and queue draining.

---

## 1. Correct Import Patterns

### 1.1 WorkManager & Hilt Worker Imports
#### ✅ CORRECT: Assisted Injection & CoroutineWorker
```kotlin
import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import androidx.work.ListenableWorker.Result
import androidx.hilt.work.HiltWorker
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Blocking Worker
```kotlin
// WRONG - Blocking Worker instead of CoroutineWorker
import androidx.work.Worker
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: HiltWorker Assisted Inject
```kotlin
@HiltWorker
class OutboxSyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted workerParams: WorkerParameters,
    private val outboxDao: OutboxEventDao,
) : CoroutineWorker(context, workerParams)
```

### 2.2 ❌ INCORRECT: Missing Assisted Annotations
```kotlin
// WRONG - Standard constructor without @Assisted
class BadWorker(context: Context, params: WorkerParameters) : CoroutineWorker(context, params)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: doWork Coroutine Implementation
```kotlin
override suspend fun doWork(): Result {
    val pending = outboxDao.getPendingEvents()
    return Result.success()
}
```

### 3.2 ❌ INCORRECT: Non-Suspended Work
```kotlin
// WRONG - Overriding synchronous doWork
fun doWork(): Result
```
