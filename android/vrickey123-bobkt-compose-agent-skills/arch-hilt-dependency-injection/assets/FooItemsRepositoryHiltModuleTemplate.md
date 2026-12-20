```kotlin
package com.example.fooapp.feature.foo_list.data.di

import com.example.fooapp.feature.foo_list.data.repository.OfflineFirstFooItemsRepository
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

/**
 * Hilt module binding repository implementations to their domain interfaces.
 *
 * Rules (DD1):
 * - Domain interfaces live in the domain/feature-api module.
 * - Implementations live in the data/feature-data module.
 * - Bound via Hilt at compile-time to maintain clean architectural boundaries.
 */
@Module
@InstallIn(SingletonComponent::class)
abstract class FooItemsRepositoryHiltModule {

    @Binds
    @Singleton
    abstract fun bindFooItemsRepository(
        impl: OfflineFirstFooItemsRepository
    ): FooItemsRepository
}
```
