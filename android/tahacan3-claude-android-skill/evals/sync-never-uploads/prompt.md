---
runs: 3
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

My Android app syncs Room rows to Firestore. New rows upload fine, but rows created before I added sync (an earlier app version) never upload. Here is the code:

```kotlin
@Entity data class Entry(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val text: String,
    val updatedAt: Long,
    val syncedAt: Long = 0,
)

// Migration 3 -> 4 added the column:
// ALTER TABLE Entry ADD COLUMN syncedAt INTEGER NOT NULL DEFAULT 0

@Query("SELECT * FROM Entry WHERE updatedAt > syncedAt")
suspend fun pending(): List<Entry>
```

Why don't they upload, and what is the right fix? Also, is there anything else in this design that will cause trouble when the same user syncs from two devices? Answer in under 300 words.
