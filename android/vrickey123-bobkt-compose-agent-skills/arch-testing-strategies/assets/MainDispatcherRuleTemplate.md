```kotlin
package com.example.fooapp.core.testing.rule

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.rules.TestWatcher
import org.junit.runner.Description

/**
 * Layer 2: Reusable Coroutine Test Rule (Return Zero Testing Architecture).
 *
 * Invariants:
 * - Deterministic Virtual Time: Swaps [Dispatchers.Main] with a controlled [TestDispatcher].
 * - StandardTestDispatcher (Default): Queues coroutines on a virtual scheduler. Coroutines execute
 *   only when explicitly prompted via runTest, advanceUntilIdle(), or advanceTimeBy().
 * - UnconfinedTestDispatcher (Optional): Eagerly executes new coroutines up to the first suspension point.
 * - Hermetic Cleanup: Resets [Dispatchers.Main] in [finished] to prevent thread pollution across test cases.
 *
 * Usage in ViewModels / Presenters:
 * ```kotlin
 * @get:Rule
 * val mainDispatcherRule = MainDispatcherRule()
 * ```
 */
class MainDispatcherRule(
    val testDispatcher: TestDispatcher = StandardTestDispatcher()
) : TestWatcher() {

    override fun starting(description: Description) {
        super.starting(description)
        Dispatchers.setMain(testDispatcher)
    }

    override fun finished(description: Description) {
        super.finished(description)
        Dispatchers.resetMain()
    }
}
```
