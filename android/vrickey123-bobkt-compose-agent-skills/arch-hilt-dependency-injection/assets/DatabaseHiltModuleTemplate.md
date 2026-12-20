```kotlin
package com.example.fooapp.core.database.di

import android.content.Context
import androidx.room.Room
import androidx.room.RoomDatabase
import com.example.fooapp.core.database.AppDatabase
import com.example.fooapp.core.database.dao.FooItemEntityDao
import com.example.fooapp.core.database.dao.OutboxActionDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseHiltModule {

    @Provides
    @Singleton
    fun provideAppDatabase(
        @ApplicationContext context: Context
    ): AppDatabase {
        return Room.databaseBuilder(
            context,
            AppDatabase::class.java,
            "returnzero-app.db"
        ).fallbackToDestructiveMigration().build()
    }

    @Provides
    @Singleton
    fun provideRoomDatabase(database: AppDatabase): RoomDatabase = database

    @Provides
    fun provideFooItemEntityDao(database: AppDatabase): FooItemEntityDao = database.fooItemEntityDao()

    @Provides
    fun provideOutboxActionDao(database: AppDatabase): OutboxActionDao = database.outboxActionDao()
}
```
