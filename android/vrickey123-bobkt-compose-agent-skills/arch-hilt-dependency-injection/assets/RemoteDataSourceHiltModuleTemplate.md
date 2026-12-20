```kotlin
package com.example.fooapp.core.network.di

import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.client.RetrofitRemoteDataSource
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import kotlinx.serialization.InternalSerializationApi
import javax.inject.Singleton

/**
 * Hilt module binding [RetrofitRemoteDataSource] implementation
 * to the canonical [RemoteDataSource] interface.
 *
 * Adheres to Dependency Inversion:
 * - Feature repositories consume the abstract [RemoteDataSource] interface.
 * - Hilt injects the concrete [RetrofitRemoteDataSource] at compile time.
 */
@OptIn(InternalSerializationApi::class)
@Module
@InstallIn(SingletonComponent::class)
abstract class RemoteDataSourceHiltModule {

    @Binds
    @Singleton
    abstract fun bindRemoteDataSource(
        impl: RetrofitRemoteDataSource
    ): RemoteDataSource
}
```
