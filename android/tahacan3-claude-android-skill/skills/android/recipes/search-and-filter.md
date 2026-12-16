# Search and filter

A search field above the list. Matching ignores case and accents, so "cafe" finds "Café" and "istanbul" finds
"İSTANBUL".

## Why in memory, not SQL `LIKE`

SQLite's `LIKE` folds case only for ASCII: `'İ' LIKE 'i'` is false, and accents never match. For lists up to a few
thousand rows, filtering the already-loaded list in Kotlin is instant and handles every language. Past that, use a
Room FTS4 table (`@Fts4`) and keep the same normalization for the query.

## 1. The rule (domain)

```kotlin
// domain/Search.kt
package com.example.starter.domain

import java.text.Normalizer

object Search {
    private val marks = Regex("\\p{Mn}+")

    /** Lowercase without the device locale, then drop accents. "İ", "I", "ı" and "i" all become "i". */
    fun key(text: String): String =
        Normalizer.normalize(text.lowercase(java.util.Locale.ROOT).replace('ı', 'i'), Normalizer.Form.NFD)
            .replace(marks, "")

    fun filter(items: List<Item>, query: String): List<Item> {
        val q = key(query.trim())
        if (q.isEmpty()) return items
        return items.filter { key(it.title).contains(q) || key(it.note).contains(q) }
    }
}
```

Test it like any rule:

```kotlin
class SearchTest {
    private fun item(title: String, note: String = "") = Item(1, title, note, 0, 0)

    @Test fun `case and accents are ignored`() {
        val items = listOf(item("Café"), item("İSTANBUL trip"), item("Milk", note = "ışık"))
        assertEquals(listOf("Café"), Search.filter(items, "cafe").map { it.title })
        assertEquals(listOf("İSTANBUL trip"), Search.filter(items, "istanbul").map { it.title })
        assertEquals(listOf("Milk"), Search.filter(items, "ISIK").map { it.title })
    }

    @Test fun `blank query keeps everything`() {
        assertEquals(2, Search.filter(listOf(item("a"), item("b")), "  ").size)
    }
}
```

## 2. ViewModel

Keep the query in the ViewModel and combine it with the data:

```kotlin
data class ItemListState(
    val loading: Boolean = true,
    val items: List<Item> = emptyList(),
    val query: String = "",
    val total: Int = 0,          // before filtering: 0 means "no items at all", not "no matches"
)

class ItemListViewModel(repository: ItemRepository) : ViewModel() {
    private val query = MutableStateFlow("")

    val state: StateFlow<ItemListState> = combine(repository.items, query) { items, q ->
        ItemListState(loading = false, items = Search.filter(items, q), query = q, total = items.size)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ItemListState())

    fun onQueryChange(value: String) { query.value = value }
}
```

## 3. UI

Pass `onQueryChange` into `ItemListContent`. Show the field only when there are items; keep the "no items" empty
state for `total == 0` and add a separate "no matches" state:

```kotlin
// inside the LazyColumn, before the count
item(key = "search") {
    OutlinedTextField(
        value = state.query,
        onValueChange = onQueryChange,
        placeholder = { Text(stringResource(R.string.search_hint)) },
        leadingIcon = { Icon(Icons.Outlined.Search, contentDescription = null) },
        trailingIcon = {
            if (state.query.isNotEmpty()) IconButton(onClick = { onQueryChange("") }) {
                Icon(Icons.Outlined.Close, contentDescription = stringResource(R.string.search_clear))
            }
        },
        singleLine = true,
        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
        modifier = Modifier.fillMaxWidth(),
    )
}
if (state.items.isEmpty()) item(key = "no-match") {
    Text(stringResource(R.string.search_no_match, state.query), modifier = Modifier.padding(vertical = 24.dp))
}
```

Change the branches in `ItemListContent` to `state.total == 0 -> EmptyState(onAdd)` and use `state.total` for the
FAB condition. Tests and previews that build `ItemListState` by hand must now set `total` too, or they show the
empty state. Strings: `search_hint` ("Search"), `search_clear` ("Clear search"), `search_no_match`
("Nothing matches “%s”").

## Check on the emulator

- Type a word with different case; type Turkish or accented letters with `ui_drive.py type` (it uses the clipboard
  for non-ASCII).
- Clear the search with the × and with select-all + delete.
- Rotate the screen: the query must survive (it lives in the ViewModel). After process death it is gone, which is
  fine for search; use `SavedStateHandle` if it must survive.
