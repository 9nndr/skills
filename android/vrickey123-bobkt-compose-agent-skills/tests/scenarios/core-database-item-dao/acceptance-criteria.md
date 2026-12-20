# Core Database Item DAO Acceptance Criteria

**Domain**: `core-database-item-dao`
**Purpose**: Skill testing acceptance criteria for Room DAO data access objects and queries.

---

## 1. Correct Import Patterns

### 1.1 Room & Flow Imports
#### ✅ CORRECT: Room Annotations
```kotlin
import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import androidx.room.Delete
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy SQLite & Raw Queries
```kotlin
// WRONG - Raw SQLite database or Cursor handling inside DAO
import android.database.Cursor
import android.database.sqlite.SQLiteDatabase
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Room Dao Interface
```kotlin
@Dao
interface FooDetailEntityDao {
    @Query("SELECT * FROM foo_detail WHERE id = :id")
    fun getDetailFlow(id: String): Flow<FooDetailEntity?>

    @Upsert
    suspend fun upsertDetail(entity: FooDetailEntity)
}
```

### 2.2 ❌ INCORRECT: Blocking Non-Flow Synchronous Queries
```kotlin
// WRONG - One-shot query must be marked suspend
@Query("SELECT * FROM foo_detail WHERE id = :id")
fun getDetail(id: String): FooDetailEntity?
```

### 2.3 ✅ CORRECT: AppDatabase Database Name Customization
```kotlin
@Provides
@Singleton
fun provideAppDatabase(@ApplicationContext context: Context): AppDatabase {
    return Room.databaseBuilder(
        context,
        AppDatabase::class.java,
        "articleApp-appdatabase.db" // Consuming app name replacing "fooApp"
    ).fallbackToDestructiveMigration().build()
}
```

### 2.4 ❌ INCORRECT: Unreplaced Template Placeholder Database Name
```kotlin
// WRONG - Database name must not retain literal "fooApp-appdatabase.db"
return Room.databaseBuilder(context, AppDatabase::class.java, "fooApp-appdatabase.db")
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Upsert Annotation for Conflict Handling
```kotlin
@Upsert
suspend fun upsertAll(entities: List<FooDetailEntity>)
```

### 3.2 ❌ INCORRECT: Deprecated Insert ConflictStrategy.REPLACE
```kotlin
// WRONG - Prefer @Upsert over @Insert(onConflict = OnConflictStrategy.REPLACE)
@Insert(onConflict = OnConflictStrategy.REPLACE)
suspend fun insert(entity: FooDetailEntity)
```
