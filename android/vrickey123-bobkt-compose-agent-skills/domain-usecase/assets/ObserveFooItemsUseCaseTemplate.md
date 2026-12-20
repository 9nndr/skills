```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

/**
 * Domain UseCase providing real-time observation of item list.
 * Zero Android imports; 100% pure Kotlin for fast JVM unit testing.
 */
class ObserveFooItemsUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(): Flow<Result<List<FooItem>, DataError.Local>> = fooItemsRepository.observeItems()
}
```
