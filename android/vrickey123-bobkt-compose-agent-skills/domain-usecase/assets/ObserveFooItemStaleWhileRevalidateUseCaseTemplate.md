```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import javax.inject.Inject

/**
 * Domain UseCase executing stale-while-revalidate strategy for item observation.
 * Emits cached Room state immediately regardless of age, and kicks off a background
 * refresh only when the device is online and the cache is missing or past [ttlMillis].
 */
class ObserveFooItemStaleWhileRevalidateUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(
        itemId: String,
        isOnline: Boolean = true,
        ttlMillis: Long = DEFAULT_TTL_MILLIS,
        nowMillis: () -> Long = System::currentTimeMillis,
        fetchedAtMillis: (FooItem) -> Long = { it.createdAt.toEpochMilliseconds() }
    ): Flow<Result<FooItem, DataError.Local>> = flow {
        var hasAttemptedRefresh = false // Prevents refresh -> Result.Error calling refresh in a loop
        fooItemsRepository.observeItem(itemId).collect { cached ->
            emit(cached)

            val isStale = when (cached) {
                is Result.Success -> (nowMillis() - fetchedAtMillis(cached.data)) >= ttlMillis
                is Result.Error -> cached.error == DataError.Local.NOT_FOUND
            }

            if (isStale && isOnline && hasAttemptedRefresh.not()) {
                hasAttemptedRefresh = true
                fooItemsRepository.refresh()
            }
        }
    }

    companion object {
        const val DEFAULT_TTL_MILLIS: Long = 15 * 60 * 1000L // 15 minutes
    }
}
```
