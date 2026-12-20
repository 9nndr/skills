```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import javax.inject.Inject

/**
 * Domain UseCase providing refresh capability for item list.
 * Adheres to vrickey123 Pattern 1 (Shared Item Model) and Option 1 (`Result<Unit, DataError.Network>`).
 * Zero Android imports; 100% pure Kotlin for fast JVM unit testing.
 */
class RefreshFooItemsUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    suspend operator fun invoke(): Result<Unit, DataError.Network> = fooItemsRepository.refresh()
}
```
