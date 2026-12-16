package com.example.starter.data

import com.example.starter.domain.Item
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

/** All reads and writes of items go through here. The clock is a parameter so tests can pin time. */
class ItemRepository(
    private val dao: ItemDao,
    private val now: () -> Long = System::currentTimeMillis,
) {
    val items: Flow<List<Item>> = dao.observeAll().map { rows -> rows.map { it.toItem() } }

    suspend fun get(id: Long): Item? = dao.get(id)?.toItem()

    /** Creates the item when [id] is null, otherwise updates it. Returns the item's id. */
    suspend fun save(id: Long?, title: String, note: String): Long {
        val time = now()
        val existing = id?.let { dao.get(it) }
        return if (existing == null) {
            dao.insert(ItemEntity(title = title.trim(), note = note.trim(), createdAt = time, updatedAt = time))
        } else {
            dao.update(existing.copy(title = title.trim(), note = note.trim(), updatedAt = time))
            existing.id
        }
    }

    suspend fun delete(id: Long) = dao.delete(id)
}
