```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import javax.inject.Inject

/**
 * Thin business logic interactor following Return Zero Use-Case Design Rule (DD1).
 * Defined in feature:foo-list-api so it can be shared across feature modules.
 *
 * Rules:
 * - Pure Kotlin: zero Android, Room, or Network imports.
 * - Encapsulates UI-agnostic validation.
 * - Keeps ViewModels unit-testable without mocking Room or SQLite.
 */
class PerformFooActionUseCase @Inject constructor(
    private val repository: FooItemsRepository
) {
    suspend operator fun invoke(
        itemId: String,
        kind: FooActionKind,
        payload: String? = null
    ): Result<Unit, DataError.Network> {
        // Business logic validation
        when (kind) {
            FooActionKind.COMMENT -> {
                require(!payload.isNullOrBlank()) { "Comment body cannot be blank" }
                require(payload.length <= 500) { "Comment exceeds maximum 500 characters" }
            }
            FooActionKind.LIKE,
            FooActionKind.UNLIKE -> Unit
        }

        // Delegate mutation to repository (which executes atomic cache update + outbox queue)
        return repository.performAction(itemId, kind, payload)
    }
}
```
