# Core Network Acceptance Criteria

**Domain**: `core-network`
**Purpose**: Skill testing acceptance criteria for network data sources, HTTP clients, and serialization.

---

## 1. Correct Import Patterns

### 1.1 Ktor & Kotlinx Serialization Imports
#### ✅ CORRECT: HTTP Client & Serialization
```kotlin
import io.ktor.client.HttpClient
import io.ktor.client.call.body
import io.ktor.client.request.get
import io.ktor.client.request.parameter
import kotlinx.serialization.Serializable
import kotlinx.serialization.SerialName
import javax.inject.Inject
import javax.inject.Singleton
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Blocking HTTP or Raw JSON Parsing
```kotlin
// WRONG - Blocking Java URL connections
import java.net.HttpURLConnection
import java.net.URL

// WRONG - Legacy org.json parser
import org.json.JSONObject
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Injectable Network Data Source
```kotlin
@Singleton
class KtorFooDetailRemoteDataSource @Inject constructor(
    private val httpClient: HttpClient,
) : FooDetailRemoteDataSource
```

### 2.2 ❌ INCORRECT: Hardcoded Base URL or Untyped Client
```kotlin
// WRONG - Instantiating client directly inside DataSource
class BadDataSource {
    val client = HttpClient()
}
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Suspend Functions Returning Typed DTOs
```kotlin
override suspend fun fetchDetail(itemId: String): NetworkDetail {
    return httpClient.get("v1/items/$itemId").body()
}
```

### 3.2 ❌ INCORRECT: Blocking Calls Without Suspend
```kotlin
// WRONG - Network calls must be suspend functions
fun fetchDetail(itemId: String): NetworkDetail
```
