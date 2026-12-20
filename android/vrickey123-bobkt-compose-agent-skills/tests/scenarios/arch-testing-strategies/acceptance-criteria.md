# Architecture Testing Strategies Acceptance Criteria

**Domain**: `arch-testing-strategies`
**Purpose**: Skill testing acceptance criteria for validating generated test code across the 5-layer test pyramid.

---

## 1. Correct Import Patterns

### 1.1 Test Runner & Coroutine Imports
#### ✅ CORRECT: Standard Test Runners & Dispatchers
```kotlin
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.TestDispatcher
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
```

### 1.2 Compose & Hilt Test Imports
#### ✅ CORRECT: Test Rules & Assertions
```kotlin
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.assertIsDisplayed
import dagger.hilt.android.testing.HiltAndroidRule
import dagger.hilt.android.testing.HiltAndroidTest
```

### 1.3 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Forbidden Imports & Deprecated Annotations
```kotlin
// WRONG - Hardcoded Thread.sleep instead of Coroutines Test
import java.lang.Thread

// WRONG - Using JUnit 5 runner with AndroidJUnit4 test rules
import org.junit.jupiter.api.Test

// WRONG - LiveData test helpers in pure Flow architecture
import androidx.arch.core.executor.testing.InstantTaskExecutorRule
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Hilt & Compose Rule Ordering
```kotlin
@get:Rule(order = 0)
val hiltRule = HiltAndroidRule(this)

@get:Rule(order = 1)
val composeTestRule = createAndroidComposeRule<MainActivity>()
```

### 2.2 ❌ INCORRECT: Inverted or Missing Order
```kotlin
// WRONG - Compose rule executed before Hilt rule causes injector crash
@get:Rule
val composeTestRule = createAndroidComposeRule<MainActivity>()

@get:Rule
val hiltRule = HiltAndroidRule(this)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Coroutine Testing with runTest & MainDispatcherRule
```kotlin
@get:Rule
val mainDispatcherRule = MainDispatcherRule()

@Test
fun loadsDataSuccessfully() = runTest {
    val viewModel = MyViewModel(fakeRepository)
    advanceUntilIdle()
    assertEquals(UiState.Success, viewModel.uiState.value)
}
```

### 3.2 ❌ INCORRECT: runBlocking in Unit Tests
```kotlin
// WRONG - runBlocking blocks thread instead of virtual time control
@Test
fun loadsDataSuccessfully() = runBlocking {
    val viewModel = MyViewModel(fakeRepository)
}
```
