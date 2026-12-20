```kotlin
package com.example.fooapp.feature.foo_detail.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooItemDetail
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine
import javax.inject.Inject

/**
 * Domain UseCase combining multiple cold flows into a unified presentation model.
 * Adheres to Return Zero Use-Case Design Rule (DD1) for multi-stream reads.
 */
class GetFooItemDetailUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(itemId: String): Flow<Result<FooItemDetail, DataError.Local>> =
        combine(
            fooItemsRepository.observeItem(itemId),
            fooItemsRepository.observeComments(itemId)
        ) { itemResult, commentsResult ->
            when {
                itemResult is Result.Error -> Result.Error(itemResult.error)
                commentsResult is Result.Error -> Result.Error(commentsResult.error)
                itemResult is Result.Success && commentsResult is Result.Success ->
                    Result.Success(FooItemDetail(item = itemResult.data, comments = commentsResult.data))
                else -> Result.Error(DataError.Local.CORRUPTED)
            }
        }
}
```