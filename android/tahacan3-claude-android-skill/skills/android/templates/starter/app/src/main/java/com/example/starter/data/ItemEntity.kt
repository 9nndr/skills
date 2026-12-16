package com.example.starter.data

import androidx.room.Entity
import androidx.room.PrimaryKey
import com.example.starter.domain.Item

@Entity(tableName = "items")
data class ItemEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val title: String,
    val note: String,
    val createdAt: Long,
    val updatedAt: Long,
)

fun ItemEntity.toItem() = Item(id = id, title = title, note = note, createdAt = createdAt, updatedAt = updatedAt)
