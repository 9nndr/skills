package com.example.starter.data

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.emptyPreferences
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.example.starter.domain.ThemeMode
import java.io.IOException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.map

// One DataStore per file per process: the delegate must stay top-level.
private val Context.settingsStore by preferencesDataStore(name = "settings")

/** Small key-value settings. Anything that grows into a list of records belongs in Room. */
class Settings(private val store: DataStore<Preferences>) {
    constructor(context: Context) : this(context.applicationContext.settingsStore)

    private object Keys {
        val theme = stringPreferencesKey("theme")
    }

    val theme: Flow<ThemeMode> = store.data
        .catch { if (it is IOException) emit(emptyPreferences()) else throw it }
        .map { prefs -> prefs[Keys.theme]?.let { name -> ThemeMode.entries.find { it.name == name } } ?: ThemeMode.SYSTEM }
        .distinctUntilChanged()

    suspend fun setTheme(mode: ThemeMode) {
        store.edit { it[Keys.theme] = mode.name }
    }
}
