# App Navigation Acceptance Criteria

**Domain**: `app-navigation`
**Purpose**: Skill testing acceptance criteria for type-safe Compose Navigation 3 and route definitions.

---

## 1. Correct Import Patterns

### 1.1 Type-Safe Navigation & Serialization Imports
#### ✅ CORRECT: Type-Safe Route Declarations
```kotlin
import kotlinx.serialization.Serializable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Fragile String-Concatenated Routes
```kotlin
// WRONG - Manual string URL concatenation for routes
val route = "detail_screen/" + itemId
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Kotlinx Serializable Route Objects
```kotlin
@Serializable
data class FooDetailRoute(val itemId: String)

@Serializable
object FooListRoute
```

### 2.2 ❌ INCORRECT: Non-Serializable Route Classes
```kotlin
// WRONG - Missing @Serializable annotation prevents type-safe argument passing
data class FooDetailRoute(val itemId: String)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Type-Safe NavHost Composable Destination
```kotlin
composable<FooDetailRoute> { backStackEntry ->
    val route: FooDetailRoute = backStackEntry.toRoute()
    FooDetailRoute(
        itemId = route.itemId,
        onBackClick = { navController.popBackStack() },
    )
}
```

### 3.2 ❌ INCORRECT: String-Based Route Parsing
```kotlin
// WRONG - String route pattern with manual string arguments
composable("detail/{id}") { entry ->
    val id = entry.arguments?.getString("id")
}
```
