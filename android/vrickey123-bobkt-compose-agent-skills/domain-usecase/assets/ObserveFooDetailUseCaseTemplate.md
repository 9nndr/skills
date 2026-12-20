```kotlin
package com.example.fooapp.feature.foo_detail.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooDetail
import com.example.fooapp.feature.foo_detail.api.repository.FooDetailRepository
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject

/**
 * Domain UseCase providing real-time observation of full content detail.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 * Zero Android imports; 100% pure Kotlin for fast JVM unit testing.
 */
class ObserveFooDetailUseCase @Inject constructor(
    private val fooDetailRepository: FooDetailRepository
) {
    operator fun invoke(itemId: String): Flow<Result<FooDetail, DataError.Local>> =
        fooDetailRepository.observeDetail(itemId)
}
```
