package com.example.starter

import android.app.Application
import android.content.Context
import com.example.starter.data.AppDatabase
import com.example.starter.data.ItemRepository
import com.example.starter.data.Settings

/**
 * Builds the app's objects once. Screens, receivers, widgets and workers reach it through [Context.container].
 * Move to Hilt only when this grows painful (references/architecture-and-data.md).
 */
class AppContainer(context: Context) {
    private val appContext = context.applicationContext
    private val database by lazy { AppDatabase.create(appContext) }
    val items by lazy { ItemRepository(database.itemDao()) }
    val settings by lazy { Settings(appContext) }
}

class StarterApp : Application() {
    val container by lazy { AppContainer(this) }
}

val Context.container: AppContainer get() = (applicationContext as StarterApp).container
