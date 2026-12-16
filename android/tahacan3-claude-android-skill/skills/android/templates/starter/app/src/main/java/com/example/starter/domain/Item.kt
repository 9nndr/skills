package com.example.starter.domain

/** What the app is about. Plain Kotlin: no Android or Room types, so rules and tests stay simple. */
data class Item(
    val id: Long,
    val title: String,
    val note: String,
    val createdAt: Long,
    val updatedAt: Long,
)

/** Rules return values, not text: the UI turns them into a sentence in the current language. */
sealed interface TitleError {
    data object Blank : TitleError
    data class TooLong(val max: Int) : TitleError
}

object ItemRules {
    const val MAX_TITLE_LENGTH = 80

    fun validateTitle(title: String): TitleError? = when {
        title.isBlank() -> TitleError.Blank
        title.trim().length > MAX_TITLE_LENGTH -> TitleError.TooLong(MAX_TITLE_LENGTH)
        else -> null
    }
}
