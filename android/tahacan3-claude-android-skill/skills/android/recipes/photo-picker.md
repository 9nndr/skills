# A photo per item (no permission)

The system photo picker returns only the photo the user chose, so the app declares **no** storage or media
permission. The returned `Uri` is temporary, so the app copies a downscaled JPEG into its own storage and keeps the
file name in Room. This recipe also shows a complete Room migration with its test.

## 1. Database: a new column and a migration

```kotlin
// ItemEntity: nullable, because existing rows have no photo ("never set" is null, not "")
val photo: String? = null,

// Item (domain) gets the same field; update toItem() and ItemRepository.restore if present.

// AppDatabase
@Database(entities = [ItemEntity::class], version = 2, exportSchema = true)
abstract class AppDatabase : RoomDatabase() {
    abstract fun itemDao(): ItemDao

    companion object {
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE items ADD COLUMN photo TEXT")
            }
        }

        fun create(context: Context): AppDatabase =
            Room.databaseBuilder(context, AppDatabase::class.java, "app.db").addMigrations(MIGRATION_1_2).build()
    }
}
```

Build once so Room writes `app/schemas/<package>.data.AppDatabase/2.json`, and commit it with `1.json`.

Migration test that works on Windows too (`MigrationTestHelper` splits paths on `/`): create version 1 by hand,
then let Room open it.

```kotlin
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], application = Application::class)
class MigrationTest {
    @Test fun `1 to 2 keeps rows and adds an empty photo`() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val name = "migration-test.db"
        context.deleteDatabase(name)
        context.openOrCreateDatabase(name, 0, null).use { db ->
            // Copied from app/schemas/.../1.json: createSql and the identity hash.
            db.execSQL("CREATE TABLE IF NOT EXISTS `items` (`id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, `title` TEXT NOT NULL, `note` TEXT NOT NULL, `createdAt` INTEGER NOT NULL, `updatedAt` INTEGER NOT NULL)")
            db.execSQL("CREATE TABLE IF NOT EXISTS room_master_table (id INTEGER PRIMARY KEY,identity_hash TEXT)")
            db.execSQL("INSERT OR REPLACE INTO room_master_table (id,identity_hash) VALUES(42, '<identityHash from 1.json>')")
            db.execSQL("INSERT INTO items (title, note, createdAt, updatedAt) VALUES ('Old', '', 1, 1)")
            db.version = 1
        }
        val room = Room.databaseBuilder(context, AppDatabase::class.java, name)
            .addMigrations(AppDatabase.MIGRATION_1_2).allowMainThreadQueries().build()
        val row = runBlocking { room.itemDao().get(1) }!!
        assertEquals("Old", row.title)
        assertNull(row.photo)
        room.close()
    }
}
```

## 2. Copy the picked photo into app storage

```kotlin
// data/PhotoStore.kt
class PhotoStore(private val context: Context) {
    private val dir get() = File(context.filesDir, "photos").apply { mkdirs() }

    fun file(name: String) = File(dir, name)

    /** Decodes, shrinks to [maxSide] px and re-encodes as JPEG. Re-encoding also drops EXIF data such as location. */
    suspend fun import(uri: Uri, maxSide: Int = 1600): String = withContext(Dispatchers.IO) {
        val bitmap = if (Build.VERSION.SDK_INT >= 28) {
            // ImageDecoder applies the EXIF rotation; BitmapFactory does not.
            ImageDecoder.decodeBitmap(ImageDecoder.createSource(context.contentResolver, uri)) { decoder, info, _ ->
                val scale = maxSide.toFloat() / maxOf(info.size.width, info.size.height)
                if (scale < 1f) decoder.setTargetSize((info.size.width * scale).toInt(), (info.size.height * scale).toInt())
                decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
            }
        } else {
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            context.contentResolver.openInputStream(uri).use { BitmapFactory.decodeStream(it, null, bounds) }
            var sample = 1
            while (maxOf(bounds.outWidth, bounds.outHeight) / (sample * 2) >= maxSide) sample *= 2
            context.contentResolver.openInputStream(uri).use {
                BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = sample })
            } ?: error("cannot decode $uri")
        }
        val name = "${UUID.randomUUID()}.jpg"
        file(name).outputStream().use { bitmap.compress(Bitmap.CompressFormat.JPEG, 85, it) }
        name
    }

    fun delete(name: String?) { if (name != null) file(name).delete() }
}
```

Put `val photos by lazy { PhotoStore(appContext) }` in the container. Store only the file name, never the absolute
path: the path changes when the data is restored to another phone.

Delete the file when the item is deleted or its photo replaced (in the repository, after the database write). With
swipe-to-delete's undo, delete the file only when the snackbar times out, or keep orphan files and clean them up at
start-up by comparing the folder with the database.

## 3. Pick and show

```kotlin
// ItemEditScreen
val pick = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
    if (uri != null) viewModel.onPhotoPicked(uri)        // the ViewModel calls photos.import(uri) and keeps the name
}
OutlinedButton(onClick = { pick.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }) {
    Text(stringResource(R.string.edit_add_photo))
}
state.photo?.let { PhotoThumb(photos.file(it)) }
```

```kotlin
@Composable
fun PhotoThumb(file: File, modifier: Modifier = Modifier) {
    val bitmap by produceState<ImageBitmap?>(null, file) {
        value = withContext(Dispatchers.IO) { BitmapFactory.decodeFile(file.path)?.asImageBitmap() }
    }
    bitmap?.let {
        Image(it, contentDescription = null, contentScale = ContentScale.Crop,
            modifier = modifier.fillMaxWidth().aspectRatio(4f / 3f).clip(MaterialTheme.shapes.medium))
    }
}
```

For many images in a scrolling list, use an image library (Coil) with a memory cache instead of `produceState`.

## Backup

Add `<include domain="file" path="photos/" />` to both backup rule files if photos should survive a phone change.
Android's cloud backup has a 25 MB limit per app; past that, nothing is backed up, so count before including.

## Check on the emulator

The emulator's photo picker shows a few sample images after the camera app has taken one, or push one:
`adb -s emulator-5554 push photo.jpg /sdcard/Pictures/` then
`adb -s emulator-5554 shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/photo.jpg`.
Pick a portrait photo (rotation), install the previous build, add items, then install this one over it with
`install -r`: the old items must still be there (the migration ran).
