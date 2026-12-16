# Export and import as CSV

"Export" writes every item to a CSV file where the user chooses (Downloads, Drive, a USB stick); "Import" reads one
back. The system file dialogs (Storage Access Framework) need no storage permission.

## 1. The format (domain, fully unit-tested)

```kotlin
// domain/Csv.kt
object Csv {
    /** Excel reads a CSV without this mark as the local code page and garbles non-ASCII letters. */
    private const val BOM = "\uFEFF"

    fun write(rows: List<List<String>>): String = BOM + rows.joinToString("\r\n") { row ->
        row.joinToString(",") { field ->
            if (field.any { it == ',' || it == '"' || it == '\n' || it == '\r' }) "\"" + field.replace("\"", "\"\"") + "\""
            else field
        }
    } + "\r\n"

    /** RFC 4180: quoted fields may hold commas, quotes ("") and line breaks. Accepts \n or \r\n. */
    fun read(text: String): List<List<String>> {
        val rows = mutableListOf<List<String>>()
        var row = mutableListOf<String>()
        val field = StringBuilder()
        var quoted = false
        var i = if (text.startsWith(BOM)) 1 else 0
        while (i < text.length) {
            val c = text[i]
            when {
                quoted && c == '"' && text.getOrNull(i + 1) == '"' -> { field.append('"'); i++ }
                c == '"' -> quoted = !quoted
                !quoted && c == ',' -> { row.add(field.toString()); field.clear() }
                !quoted && (c == '\n' || c == '\r') -> {
                    if (c == '\r' && text.getOrNull(i + 1) == '\n') i++
                    row.add(field.toString()); field.clear(); rows.add(row); row = mutableListOf()
                }
                else -> field.append(c)
            }
            i++
        }
        if (field.isNotEmpty() || row.isNotEmpty()) { row.add(field.toString()); rows.add(row) }
        return rows
    }
}
```

```kotlin
class CsvTest {
    @Test fun `round trip keeps commas, quotes, line breaks and letters`() {
        val rows = listOf(listOf("title", "note"), listOf("Çay, şeker", "He said \"hi\"\nnext line"), listOf("", "x"))
        assertEquals(rows, Csv.read(Csv.write(rows)))
    }
    @Test fun `reads files saved without BOM and with LF`() {
        assertEquals(listOf(listOf("a", "b"), listOf("c", "d")), Csv.read("a,b\nc,d\n"))
    }
}
```

Map items to rows with a header (`title,note,createdAt`) so the file opens sensibly in a spreadsheet. On import,
find columns by header name, not position, skip rows whose title fails `ItemRules.validateTitle`, and report how
many were skipped.

## 2. Repository

```kotlin
// ItemDao: one transaction for the whole list
@Insert suspend fun insertAll(items: List<ItemEntity>)

// ItemRepository
suspend fun exportCsv(): String = Csv.write(
    listOf(listOf("title", "note", "createdAt")) +
        dao.all().map { listOf(it.title, it.note, it.createdAt.toString()) },
)

/** Returns (imported, skipped). */
suspend fun importCsv(text: String): Pair<Int, Int> {
    val rows = Csv.read(text)
    val header = rows.firstOrNull()?.map { it.trim().lowercase() } ?: return 0 to 0
    val title = header.indexOf("title").takeIf { it >= 0 } ?: return 0 to rows.size - 1
    val note = header.indexOf("note")
    val time = now()
    val (good, bad) = rows.drop(1).partition { ItemRules.validateTitle(it.getOrElse(title) { "" }) == null }
    dao.insertAll(good.map {
        ItemEntity(title = it[title].trim(), note = it.getOrElse(note) { "" }.trim(), createdAt = time, updatedAt = time)
    })
    return good.size to bad.size
}
```

with `@Query("SELECT * FROM items ORDER BY id") suspend fun all(): List<ItemEntity>` in the DAO.

## 3. UI: the system file dialogs

```kotlin
val scope = rememberCoroutineScope()
val context = LocalContext.current
val export = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/csv")) { uri ->
    if (uri != null) scope.launch {
        val csv = repository.exportCsv()
        withContext(Dispatchers.IO) {
            context.contentResolver.openOutputStream(uri, "wt")!!.use { it.write(csv.toByteArray(Charsets.UTF_8)) }
        }
    }
}
val import = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
    if (uri != null) scope.launch {
        val text = withContext(Dispatchers.IO) {
            context.contentResolver.openInputStream(uri)!!.use { it.readBytes().toString(Charsets.UTF_8) }
        }
        val (added, skipped) = repository.importCsv(text)
        // show "%d imported, %d skipped" in a snackbar (plurals)
    }
}
Button(onClick = { export.launch("items.csv") }) { Text(stringResource(R.string.settings_export)) }
// Providers label CSV differently; accept the usual types.
Button(onClick = { import.launch(arrayOf("text/csv", "text/comma-separated-values", "text/plain", "application/vnd.ms-excel")) }) {
    Text(stringResource(R.string.settings_import))
}
```

In a real app put the work in the ViewModel (as with every other action) so it survives rotation; the launcher
callbacks only hand over the `Uri`.

## Pitfalls

- `openOutputStream(uri)` without `"wt"` does not truncate on some providers: exporting a shorter file over a longer
  one leaves the old tail at the end.
- Import is additive. If the user may import the same file twice, decide on duplicates (skip same title and
  createdAt, or ask).
- Large files: read on `Dispatchers.IO`, insert in one `insertAll` (one transaction is much faster than one per row).

## Check on the emulator

Export, then open the file in the Files app (it shows text). Import it back: the count doubles. Use titles with
commas, quotes, line breaks and Turkish letters (`ui_drive.py type` handles them on an emulator).
