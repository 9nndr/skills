```kotlin
package com.example.fooapp.core.database.di

import android.content.Context
import androidx.room.Room
import androidx.room.RoomDatabase
import com.example.fooapp.core.database.AppDatabase
import com.example.fooapp.core.database.dao.FooDetailEntityDao
import com.example.fooapp.core.database.dao.FooItemEntityDao
import com.example.fooapp.core.database.dao.ItemRemoteKeyDao
import com.example.fooapp.core.database.dao.OutboxActionDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

/**
 * Hilt module providing singleton instance of AppDatabase and its Room DAOs.
 *
 * Scoped to [SingletonComponent] to ensure a single SQLite connection pool
 * across the application lifecycle.
 */
@Module
@InstallIn(SingletonComponent::class)
object AppDatabaseHiltModule {

    @Provides
    @Singleton
    fun provideAppDatabase(
        @ApplicationContext context: Context
    ): AppDatabase {
        return Room.databaseBuilder(
            context,
            AppDatabase::class.java,
            "fooApp-appdatabase.db" // Replace "fooApp" with your app name
        ).fallbackToDestructiveMigration().build()
    }

    @Provides
    @Singleton
    fun provideRoomDatabase(database: AppDatabase): RoomDatabase = database

    @Provides
    fun provideFooItemEntityDao(database: AppDatabase): FooItemEntityDao = database.fooItemEntityDao()

    @Provides
    fun provideOutboxActionDao(database: AppDatabase): OutboxActionDao = database.outboxActionDao()

    @Provides
    fun provideFooDetailEntityDao(database: AppDatabase): FooDetailEntityDao = database.fooDetailEntityDao()

    @Provides
    fun provideItemRemoteKeyDao(database: AppDatabase): ItemRemoteKeyDao = database.itemRemoteKeyDao()
}
```
