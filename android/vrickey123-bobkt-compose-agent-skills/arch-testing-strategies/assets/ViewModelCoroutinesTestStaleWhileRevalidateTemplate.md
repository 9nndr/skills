package com.example.fooapp.feature.foo_list.ui

import com.example.fooapp.core.network.observer.NetworkObserver
import com.example.fooapp.core.testing.rule.MainDispatcherRule
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.fake.FakeFooItemsRepository
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import com.google.common.truth.Truth.assertThat
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/**
 * Layer 2: ViewModel & Coroutine State Test for Discriminated Stale-While-Revalidate Pull-to-Refresh.
 *
 * Covers:
 * - Empty when local cache emits Result.Error
 * - Live when local cache emits Result.Success while online
 * - Cached(refreshing = true) while refresh is in flight, returning to Live in finally
 * - Pure isOffline StateFlow + Offline(items, snackbarMessage = null) when NetworkObserver emits offline
 * - Mapping any Result.Error via result.error.toStringRes() into short-duration UserMessage
 * - Clearing snackbarMessage via onSnackbarMessageShown(messageId) with ID race protection
 */
class FooListPullToRefreshViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var fakeRepository: FakeFooItemsRepository
    private lateinit var observeUseCase: ObserveFooItemsUseCase
    private lateinit var refreshUseCase: RefreshFooItemsUseCase
    private lateinit var performUseCase: PerformFooActionUseCase
    private lateinit var fakeNetworkObserver: FakeNetworkObserver
    private lateinit var viewModel: FooListViewModel

    @Before
    fun setUp() {
        fakeRepository = FakeFooItemsRepository()
        observeUseCase = ObserveFooItemsUseCase(fooItemsRepository = fakeRepository)
        refreshUseCase = RefreshFooItemsUseCase(fooItemsRepository = fakeRepository)
        performUseCase = PerformFooActionUseCase(repository = fakeRepository)
        fakeNetworkObserver = FakeNetworkObserver(initiallyOnline = true)

        viewModel = FooListViewModel(
            observeFooItemsUseCase = observeUseCase,
            refreshFooItemsUseCase = refreshUseCase,
            performFooActionUseCase = performUseCase,
            networkObserver = fakeNetworkObserver
        )
    }

    @Test
    fun uiState_whenRepositoryEmitsLocalError_emitsEmpty() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        fakeRepository.emitError(DataError.Local.NOT_FOUND)
        advanceUntilIdle()

        assertThat(states.last()).isEqualTo(FooListUiState.Empty)
    }

    @Test
    fun uiState_whenOnlineAndCacheAvailable_emitsLive() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        advanceUntilIdle()

        assertThat(states.last()).isEqualTo(FooListUiState.Live(items = sampleItems))
    }

    @Test
    fun onRefresh_emitsCachedRefreshingTrue_thenLiveOnCompletion() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)

        val refreshGate = CompletableDeferred<Unit>()
        fakeRepository.onRefreshHook = { refreshGate.await() }

        viewModel.onRefresh()
        assertThat(states.last()).isEqualTo(
            FooListUiState.Cached(items = sampleItems, refreshing = true)
        )

        refreshGate.complete(Unit)
        advanceUntilIdle()

        assertThat(states.last()).isEqualTo(FooListUiState.Live(items = sampleItems))
        assertThat(fakeRepository.refreshCallCount).isEqualTo(1)
    }

    @Test
    fun isOffline_transitionsUiStateToOfflineWithoutSnackbar_andReturnsToLiveWhenOnline() = runTest {
        val states = mutableListOf<FooListUiState>()
        val offlineFlags = mutableListOf<Boolean>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.isOffline.collect { offlineFlags.add(it) }
        }

        val sampleItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        fakeNetworkObserver.setOnline(false)
        advanceUntilIdle()

        assertThat(offlineFlags.last()).isTrue()
        assertThat(states.last()).isEqualTo(
            FooListUiState.Offline(items = sampleItems, snackbarMessage = null)
        )

        fakeNetworkObserver.setOnline(true)
        advanceUntilIdle()

        assertThat(offlineFlags.last()).isFalse()
        assertThat(states.last()).isEqualTo(
            FooListUiState.Live(items = sampleItems, snackbarMessage = null)
        )
    }

    @Test
    fun onRefresh_whenNetworkFails_mapsErrorViaToStringRes_andClearsByMessageId() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        fakeRepository.refreshResult = Result.Error(DataError.Network.SERVER_ERROR)

        viewModel.onRefresh()
        advanceUntilIdle()

        val liveState = states.last() as FooListUiState.Live
        assertThat(liveState.items).isEqualTo(sampleItems)
        assertThat(liveState.snackbarMessage?.messageResId).isEqualTo(R.string.error_server)

        val messageId = requireNotNull(liveState.snackbarMessage?.id)
        viewModel.onSnackbarMessageShown(messageId + 1L) // stale/unrelated ID must not clear active message
        advanceUntilIdle()
        assertThat((states.last() as FooListUiState.Live).snackbarMessage?.id).isEqualTo(messageId)

        viewModel.onSnackbarMessageShown(messageId)
        advanceUntilIdle()
        assertThat(states.last()).isEqualTo(
            FooListUiState.Live(items = sampleItems, snackbarMessage = null)
        )
    }

    @Test
    fun onLikeClicked_whenNetworkFails_mapsErrorViaToStringRes() = runTest {
        val states = mutableListOf<FooListUiState>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.collect { states.add(it) }
        }

        val sampleItems = listOf(FooItem(id = "item-1", authorId = "author-1"))
        fakeRepository.emitItems(sampleItems)
        fakeRepository.actionResult = Result.Error(DataError.Network.NO_INTERNET)

        viewModel.onLikeClicked(itemId = "item-1")
        advanceUntilIdle()

        val liveState = states.last() as FooListUiState.Live
        assertThat(liveState.snackbarMessage?.messageResId).isEqualTo(R.string.error_no_internet)
        assertThat(fakeRepository.performedActions).containsExactly(
            Triple("item-1", FooActionKind.LIKE, null)
        )
    }

    private class FakeNetworkObserver(initiallyOnline: Boolean) : NetworkObserver {
        private val onlineFlow = MutableStateFlow(initiallyOnline)

        override val isOnline: Flow<Boolean> = onlineFlow

        fun setOnline(online: Boolean) {
            onlineFlow.value = online
        }
    }
}
