# Core Database Outbox DAO Acceptance Criteria

**Domain**: `core-database-outbox-dao`
**Purpose**: Skill testing acceptance criteria for persistent transactional outbox queue and event mutations.

---

## 1. Correct Import Patterns

### 1.1 Room DAO & Transaction Imports
#### ✅ CORRECT: Room Declarations
```kotlin
import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: In-Memory Only Queue
```kotlin
// WRONG - Relying on in-memory queues instead of durable SQLite storage
import java.util.concurrent.ConcurrentLinkedQueue
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: FIFO Queue Query Pattern
```kotlin
@Dao
interface OutboxEventDao {
    @Query("SELECT * FROM outbox_events WHERE status = 'PENDING' ORDER BY createdAt ASC")
    suspend fun getPendingEvents(): List<OutboxEventEntity>

    @Upsert
    suspend fun enqueueEvent(event: OutboxEventEntity)
}
```

### 2.2 ❌ INCORRECT: Unordered Polling
```kotlin
// WRONG - Missing ORDER BY createdAt breaks FIFO event ordering
@Query("SELECT * FROM outbox_events WHERE status = 'PENDING'")
suspend fun getPendingEvents(): List<OutboxEventEntity>
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Status Update Mutation
```kotlin
@Query("UPDATE outbox_events SET status = :status, retryCount = retryCount + 1 WHERE id = :id")
suspend fun updateEventStatus(id: String, status: String)
```

### 3.2 ❌ INCORRECT: Hardcoded Blocking DB Execution
```kotlin
// WRONG - Blocking database calls on caller thread
fun enqueueEvent(event: OutboxEventEntity)
```
