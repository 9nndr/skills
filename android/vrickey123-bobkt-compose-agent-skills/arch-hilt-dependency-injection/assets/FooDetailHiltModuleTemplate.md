```kotlin
package com.example.fooapp.feature.foo_detail.data.di

import com.example.fooapp.feature.foo_detail.api.repository.FooDetailRepository
import com.example.fooapp.feature.foo_detail.data.repository.OfflineFirstFooDetailRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

/**
 * Hilt module binding OfflineFirstFooDetailRepository to its domain interface FooDetailRepository.
 * Adheres to Clean Architecture and vrickey123 Pattern 2.
 *
 * Rules:
 * - Domain interface lives in :feature:foo-detail-api
 * - Implementation lives in :feature:foo-detail-data
 * - Bound via Hilt at compile-time to maintain clean architectural boundaries.
 */
@Module
@InstallIn(SingletonComponent::class)
abstract class FooDetailHiltModule {

    @Binds
    @Singleton
    abstract fun bindFooDetailRepository(
        impl: OfflineFirstFooDetailRepository
    ): FooDetailRepository
}
```
