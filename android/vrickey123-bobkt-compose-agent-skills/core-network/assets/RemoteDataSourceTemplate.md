```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionRequest
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import kotlinx.serialization.InternalSerializationApi
import kotlinx.serialization.json.Json
import retrofit2.Retrofit
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Public interface for cross-feature network calls.
 */
@OptIn(InternalSerializationApi::class)
interface RemoteDataSource {
    suspend fun getItems(cursor: String? = null, limit: Int = 20): NetworkItemsPage
    
    suspend fun getItemDetail(itemId: String): NetworkItem

    suspend fun getDetail(itemId: String): NetworkDetail
    
    suspend fun performAction(
        itemId: String, 
        actionId: String, 
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}

@OptIn(InternalSerializationApi::class)
private interface RetrofitAppApi {
    @GET("v1/items")
    suspend fun getItems(
        @Query("cursor") cursor: String?,
        @Query("limit") limit: Int = 20
    ): NetworkItemsPage

    @GET("v1/items/{itemId}")
    suspend fun getItemDetail(
        @Path("itemId") itemId: String
    ): NetworkItem

    @GET("v1/items/{itemId}/detail")
    suspend fun getDetail(
        @Path("itemId") itemId: String
    ): NetworkDetail

    @POST("v1/items/{itemId}/actions")
    suspend fun performAction(
        @Path("itemId") itemId: String,
        @Header("Idempotency-Key") actionId: String,
        @Body action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}

/**
 * [Retrofit] backed implementation of the [RemoteDataSource].
 */
@OptIn(InternalSerializationApi::class)
@Singleton
class RetrofitRemoteDataSource @Inject constructor(
    retrofit: Retrofit,
    networkJson: Json,
) : RemoteDataSource {

    private val networkApi = retrofit.create(RetrofitAppApi::class.java)

    override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage =
        networkApi.getItems(cursor = cursor, limit = limit)

    override suspend fun getItemDetail(itemId: String): NetworkItem =
        networkApi.getItemDetail(itemId = itemId)

    override suspend fun getDetail(itemId: String): NetworkDetail =
        networkApi.getDetail(itemId = itemId)

    override suspend fun performAction(
        itemId: String,
        actionId: String,
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse =
        networkApi.performAction(
            itemId = itemId,
            actionId = actionId,
            action = action
        )
}
```
