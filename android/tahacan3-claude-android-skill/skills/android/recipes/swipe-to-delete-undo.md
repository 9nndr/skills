# Swipe to delete with undo

Swipe a row away, it is deleted at once, and a snackbar offers "Undo" for a few seconds. Deleting immediately and
restoring on undo is simpler and safer than a delayed delete: nothing is lost if the app is killed mid-snackbar, and
other screens never show a row that is "about to be deleted".

## 1. Repository: put a row back with its old id

```kotlin
// ItemDao
@Insert(onConflict = OnConflictStrategy.REPLACE)
suspend fun restore(item: ItemEntity)

// ItemRepository
suspend fun restore(item: Item) = dao.restore(
    ItemEntity(id = item.id, title = item.title, note = item.note, createdAt = item.createdAt, updatedAt = item.updatedAt),
)
```

Keeping the id matters: anything that points at the row (alarms, sync records, other tables) still matches after undo.
If the row has children with `ON DELETE CASCADE`, they are gone after the delete; restore them too, or soft-delete
(a `deletedAt` column) instead.

## 2. ViewModel

```kotlin
fun delete(item: Item) { viewModelScope.launch { repository.delete(item.id) } }
fun restore(item: Item) { viewModelScope.launch { repository.restore(item) } }
```

## 3. UI

Give the `Scaffold` a `SnackbarHostState`, and wrap each row:

```kotlin
val snackbar = remember { SnackbarHostState() }
val scope = rememberCoroutineScope()
val deletedText = stringResource(R.string.item_deleted)
val undoText = stringResource(R.string.action_undo)
val onDelete: (Item) -> Unit = { item ->
    onDeleteItem(item)
    scope.launch {
        snackbar.currentSnackbarData?.dismiss()   // a second delete replaces the first snackbar
        val result = snackbar.showSnackbar(deletedText, actionLabel = undoText, duration = SnackbarDuration.Short)
        if (result == SnackbarResult.ActionPerformed) onRestoreItem(item)
    }
}
// Scaffold(snackbarHost = { SnackbarHost(snackbar) }, ...)

items(state.items, key = { it.id }) { item ->
    SwipeToDelete(onDelete = { onDelete(item) }, modifier = Modifier.animateItem()) {
        ItemRow(item, onClick = { onOpen(item.id) }, onDelete = { onDelete(item) })
    }
}
```

```kotlin
@Composable
fun SwipeToDelete(onDelete: () -> Unit, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    val state = rememberSwipeToDismissBoxState()
    SwipeToDismissBox(
        state = state,
        modifier = modifier,
        enableDismissFromStartToEnd = false,          // one direction: fewer accidental deletes
        onDismiss = { onDelete() },
        backgroundContent = {
            Box(
                Modifier.fillMaxSize().clip(CardDefaults.shape).background(MaterialTheme.colorScheme.errorContainer)
                    .padding(horizontal = 24.dp),
                contentAlignment = Alignment.CenterEnd,
            ) {
                Icon(Icons.Outlined.Delete, contentDescription = null, tint = MaterialTheme.colorScheme.onErrorContainer)
            }
        },
        content = { content() },
    )
}
```

A swipe is invisible to TalkBack and Switch Access users. Give the row the same action in its accessibility actions:

```kotlin
// in ItemRow, on the Card's modifier
val deleteLabel = stringResource(R.string.edit_delete)
Modifier.semantics { customActions = listOf(CustomAccessibilityAction(deleteLabel) { onDelete(); true }) }
```

Strings: `item_deleted` ("Item deleted"), `action_undo` ("Undo").

## Pitfalls

- Rows need stable `key`s, or the wrong row animates away and the swipe state jumps to its neighbour.
- `SnackbarDuration.Short` is about 4 seconds; with TalkBack on, the system extends it. Do not shorten it with your
  own timer.
- The snackbar's coroutine belongs to the screen: if the user leaves the screen, undo is no longer offered but the
  delete already happened, which is the safe direction.

## Check on the emulator

Swipe a row from right to left (`adb -s emulator-5554 shell input swipe 900 <y> 100 <y> 200`), tap "Undo", the row
returns in the same place with the same content. Delete two rows quickly: one snackbar at a time, undo restores the
last one.

Wait about a second after the snackbar appears before tapping "Undo". A tap that lands while it is still sliding in
is dropped, the snackbar times out with `SnackbarResult.Dismissed` and the row stays deleted, which looks like an
undo bug but is not. Close the keyboard first, too: with it open the tap lands on a key.
