```kotlin
package com.example.fooapp.core.outbox

import android.content.Context
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.ExistingWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.example.fooapp.core.utils.Result as DomainResult
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.CancellationException
import javax.inject.Inject

/**
 * Silent Push Notification Sync Invalidation (Return Zero Deep Dive 08).
 *
 * Core Principles:
 * 1. Push is a TRIGGER ("something changed"), not a data carrier. The REST API remains
 *    the authoritative single source of truth.
 * 2. Data-only FCM payloads ensure [onMessageReceived] fires consistently across foreground,
 *    background, or freshly woken from process death.
 * 3. The receiver delegates immediately to WorkManager; [FooItemsRefreshWorker] delegates
 *    to [FooItemsRepository.refresh()], preserving single-owner cache writes.
 */
@AndroidEntryPoint
class PushSyncReceiver : FirebaseMessagingService() {

    @Inject
    lateinit var workManager: WorkManager

    override fun onMessageReceived(remoteMessage: RemoteMessage) {
        val type = remoteMessage.data["type"]

        when (type) {
            "items_changed" -> {
                // Server notified that items updated; enqueue cache refresh
                val refreshWork = OneTimeWorkRequestBuilder<FooItemsRefreshWorker>()
                    .build()
                workManager.enqueueUniqueWork(
                    "push_foo_items_refresh",
                    ExistingWorkPolicy.KEEP,
                    refreshWork
                )
            }
            "outbox_drain" -> {
                // Server triggered outbox queue flush
                val syncWork = OneTimeWorkRequestBuilder<SyncWorker>()
                    .build()
                workManager.enqueueUniqueWork(
                    "sync",
                    ExistingWorkPolicy.KEEP,
                    syncWork
                )
            }
        }
    }
}

/**
 * Background worker triggered by silent push invalidation.
 * Re-uses the exact same repository read path as a cold-start refresh.
 */
@HiltWorker
class FooItemsRefreshWorker @AssistedInject constructor(
    @Assisted appContext: Context,
    @Assisted workerParams: WorkerParameters,
    private val fooItemsRepository: FooItemsRepository
) : CoroutineWorker(appContext, workerParams) {

    override suspend fun doWork(): Result {
        return try {
            when (fooItemsRepository.refresh()) {
                is DomainResult.Success -> Result.success()
                is DomainResult.Error -> if (runAttemptCount < 3) Result.retry() else Result.failure()
            }
        } catch (e: CancellationException) {
            throw e // Never swallow coroutine cancellation
        } catch (e: Exception) {
            if (runAttemptCount < 3) Result.retry() else Result.failure()
        }
    }
}
```
