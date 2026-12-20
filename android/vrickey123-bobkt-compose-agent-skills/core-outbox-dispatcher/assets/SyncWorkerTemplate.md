```kotlin
package com.example.fooapp.core.outbox

import android.content.Context
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.network.client.RemoteDataSource
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import java.io.IOException

@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val outboxActionDao: OutboxActionDao,
    private val api: RemoteDataSource
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val ops = outboxActionDao.all()
        
        if (ops.isEmpty()) return Result.success()

        val acked = try { 
            api.sync(ops.toRequest()).acked 
        } catch (e: IOException) { 
            return Result.retry()
        }

        outboxActionDao.deleteByOpIds(acked)

        return if (outboxActionDao.count() == 0) Result.success() else Result.retry()
    }
}
```