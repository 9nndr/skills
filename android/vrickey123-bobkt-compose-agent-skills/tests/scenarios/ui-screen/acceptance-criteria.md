# UI Screen Acceptance Criteria

**Domain**: `ui-screen`
**Purpose**: Skill testing acceptance criteria for validating Jetpack Compose stateless screen and stateful route implementations.

---

## 1. Correct Import Patterns

### 1.1 Compose Layout & Material3 Imports
#### ✅ CORRECT: Standard Compose Declarations
```kotlin
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.material3.Scaffold
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.ui.tooling.preview.Preview
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Forbidden Coupling & Leaky Types
```kotlin
// WRONG - Passing ViewModel directly into leaf Composable hurts previewability
import androidx.lifecycle.viewmodel.compose.viewModel

// WRONG - Using XML views or legacy View bindings in pure Compose
import android.widget.TextView
import android.view.View
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Stateful Route / Stateless Screen Separation
```kotlin
@Composable
fun FooDetailRoute(
    viewModel: FooDetailViewModel = hiltViewModel(),
    onBackClick: () -> Unit,
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    FooDetailScreen(
        uiState = uiState,
        onBackClick = onBackClick,
    )
}

@Composable
fun FooDetailScreen(
    uiState: FooDetailUiState,
    onBackClick: () -> Unit,
    modifier: Modifier = Modifier,
)
```

### 2.2 ❌ INCORRECT: Tightly Coupled Composable
```kotlin
// WRONG - Leaf screen depends directly on Hilt ViewModel
@Composable
fun FooDetailScreen(viewModel: FooDetailViewModel = hiltViewModel())
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Preview with Parameter Provider or Default States
```kotlin
@Preview(showBackground = true)
@Composable
private fun FooDetailScreenPreview() {
    MaterialTheme {
        FooDetailScreen(
            uiState = FooDetailUiState.Success(title = "Preview Detail"),
            onBackClick = {},
        )
    }
}
```

### 3.2 ❌ INCORRECT: Missing Modifier Parameter
```kotlin
// WRONG - Composable must accept Modifier as optional parameter
@Composable
fun FooDetailScreen(uiState: FooDetailUiState)
```
