# Home screen widget (latest items)

A resizable widget that lists the newest three items, shows "+N more", opens the app when tapped and has an
"Add item" button. It is written with Jetpack Glance; read `references/widgets.md` first for what Glance can and
cannot draw. The "Add item" button uses the deep link of `deep-links.md`; without that recipe, point it at
`Intent(context, MainActivity::class.java)` instead.

## 1. Dependencies

```toml
# libs.versions.toml (Glance is not part of the Compose BOM; 1.2.0 was the latest stable on Google Maven in Dec 2026)
glance = "1.2.0"
androidx-glance-appwidget = { group = "androidx.glance", name = "glance-appwidget", version.ref = "glance" }
androidx-glance-material3 = { group = "androidx.glance", name = "glance-material3", version.ref = "glance" }
```

`implementation(libs.androidx.glance.appwidget)` and `implementation(libs.androidx.glance.material3)`.

## 2. The widget and its receiver

```kotlin
package com.example.app.ui.widget

import android.content.Context
import android.content.Intent
import androidx.core.net.toUri
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.glance.GlanceId
import androidx.glance.GlanceModifier
import androidx.glance.GlanceTheme
import androidx.glance.appwidget.action.actionStartActivity
import androidx.glance.action.clickable
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.provideContent
import androidx.glance.appwidget.cornerRadius
import androidx.glance.background
import androidx.glance.layout.Alignment
import androidx.glance.layout.Column
import androidx.glance.layout.Row
import androidx.glance.layout.Spacer
import androidx.glance.layout.fillMaxSize
import androidx.glance.layout.fillMaxWidth
import androidx.glance.layout.height
import androidx.glance.layout.padding
import androidx.glance.text.FontWeight
import androidx.glance.text.Text
import androidx.glance.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.glance.LocalContext
import androidx.glance.appwidget.components.FilledButton
import com.example.app.MainActivity
import com.example.app.R
import com.example.app.container
import com.example.app.domain.Item

private const val MAX_ROWS = 3

class ItemsWidget : GlanceAppWidget() {
    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val repository = context.container.items
        provideContent {
            // Collect inside the content: while the widget's session is alive Glance does not call provideGlance
            // again, so a one-shot read here would show stale data.
            val items by repository.items.collectAsState(initial = null)
            GlanceTheme { Content(items) }
        }
    }

    @androidx.compose.runtime.Composable
    private fun Content(items: List<Item>?) {
        val context = LocalContext.current
        val open = actionStartActivity(Intent(context, MainActivity::class.java))
        Column(
            GlanceModifier.fillMaxSize().background(GlanceTheme.colors.widgetBackground).cornerRadius(24.dp).padding(16.dp).clickable(open),
        ) {
            Row(GlanceModifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(
                    context.getString(R.string.widget_label),
                    style = TextStyle(color = GlanceTheme.colors.onSurface, fontSize = 16.sp, fontWeight = FontWeight.Medium),
                    modifier = GlanceModifier.defaultWeight(),
                )
                // Opens the "new item" screen through the deep link of the deep-links recipe.
                FilledButton(
                    text = context.getString(R.string.widget_add),
                    onClick = actionStartActivity(Intent(Intent.ACTION_VIEW, "myapp://item".toUri()).setPackage(context.packageName)),
                )
            }
            Spacer(GlanceModifier.height(8.dp))
            if (items == null) {
                // Not loaded yet: draw only the frame, not a wrong "empty" message.
            } else if (items.isEmpty()) {
                Text(context.getString(R.string.widget_empty), style = TextStyle(color = GlanceTheme.colors.onSurfaceVariant, fontSize = 14.sp))
            } else {
                items.take(MAX_ROWS).forEach { item ->
                    Text(
                        item.title,
                        maxLines = 1,
                        style = TextStyle(color = GlanceTheme.colors.onSurface, fontSize = 14.sp),
                        modifier = GlanceModifier.fillMaxWidth().padding(vertical = 2.dp),
                    )
                }
                val more = items.size - MAX_ROWS
                if (more > 0) {
                    Text(
                        context.resources.getQuantityString(R.plurals.widget_more, more, more),
                        style = TextStyle(color = GlanceTheme.colors.onSurfaceVariant, fontSize = 12.sp),
                    )
                }
            }
        }
    }
}

class ItemsWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = ItemsWidget()
}
```

Two details that cost a debugging round:

- `actionStartActivity(Intent)` is `androidx.glance.appwidget.action.actionStartActivity`. The same name in
  `androidx.glance.action` takes a `ComponentName` and gives a confusing type error.
- **Collect the data inside `provideContent`.** While the widget's session is alive, Glance does not call
  `provideGlance` again on `updateAll()`. A one-shot read before `provideContent` showed the old list until the session
  ended. A flow collected with `collectAsState` updates the open session.

## 3. Declare it

```xml
<!-- AndroidManifest.xml, inside <application> -->
<receiver android:name=".ui.widget.ItemsWidgetReceiver" android:exported="true" android:label="@string/widget_label">
    <intent-filter>
        <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
    </intent-filter>
    <meta-data android:name="android.appwidget.provider" android:resource="@xml/items_widget_info" />
</receiver>
```

```xml
<!-- res/xml/items_widget_info.xml -->
<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:description="@string/widget_description"
    android:minWidth="180dp"
    android:minHeight="110dp"
    android:minResizeWidth="110dp"
    android:minResizeHeight="110dp"
    android:resizeMode="horizontal|vertical"
    android:targetCellWidth="3"
    android:targetCellHeight="2"
    android:updatePeriodMillis="0"
    android:widgetCategory="home_screen" />
```

Strings: `widget_label`, `widget_description`, `widget_empty`, `widget_add`, and a `widget_more` plural ("+%d more").
`updatePeriodMillis="0"` turns the system timer off: the app refreshes the widget itself (next step).

## 4. Refresh after data changes

One place, debounced, in the `Application` class (the starter's `TryoutApp`-style class). This also covers changes
made from a notification action, an import or a sync:

```kotlin
@OptIn(FlowPreview::class)
override fun onCreate() {
    super.onCreate()
    CoroutineScope(SupervisorJob() + Dispatchers.Default).launch {
        container.items.items.debounce(300).collectLatest { ItemsWidget().updateAll(this@MyApp) }
    }
}
```

## What was checked on the emulator

Debug build, API 37 emulator, the stock launcher:

- Long-press the home screen, Widgets, the app, "Add": the widget appears with the 3 x 2 default size.
- Empty database shows "No items yet"; adding items in the app updates the widget (newest first, three rows, then "+2 more").
- "Add item" opens the new-item screen through the deep link; tapping the body opens the app.
- Unit tests, lint and a release build with R8 pass.

Not tried: resizing to other grid sizes, dark theme of the widget, tablets and foldables, other launchers.

## Pitfalls

- **Preview.** Without `android:previewLayout` or `android:previewImage` the widget picker shows only the app icon.
  Add a preview before release; it is the widget's store listing.
- Glance renders `RemoteViews`: only Glance's composables work. Keep lists short; for long lists use `LazyColumn` from
  Glance with item ids, and test the slowest phone you support.
- The widget's text lives in `strings.xml` like everything else; plurals need the real quantity, not a pre-formatted string.
- Widgets run in the app's process: a crash in `provideContent` removes the widget content for every user of it.
  Wrap risky work in the repository, not the composable.
- The Application-level collector keeps the process busy only while the app process lives; do not start a service
  just to refresh a widget.
